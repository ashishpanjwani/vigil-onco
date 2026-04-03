import json
import os
from datetime import date, datetime
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response
from pydantic import BaseModel

load_dotenv()

from models import get_db, init_db, row_to_dict

# ── Clinical helpers ───────────────────────────────────────────────────────────

_FERTILITY_RISK_TYPES = {"alkylating_agent"}
_FERTILITY_RISK_AGENTS = {"busulfan", "melphalan", "procarbazine", "lomustine", "carmustine", "thiotepa"}
_FERTILITY_RISK_SITES = {"pelvic", "abdominal", "testicular", "craniospinal", "abdomen", "pelvis"}


def compute_fertility_flag(treatment_history: list) -> bool:
    for t in treatment_history:
        if t.get("type") in _FERTILITY_RISK_TYPES:
            return True
        if t.get("type") == "radiation" and any(
            site in t.get("site", "").lower() for site in _FERTILITY_RISK_SITES
        ):
            return True
        if any(agent in t.get("agent", "").lower() for agent in _FERTILITY_RISK_AGENTS):
            return True
    return False


def compute_age_alerts(dob_str: str, treatment_history: list) -> list[str]:
    try:
        dob = date.fromisoformat(dob_str)
    except Exception:
        return []
    today = date.today()
    age = today.year - dob.year - ((today.month, today.day) < (dob.month, dob.day))

    alerts = []

    has_chest_rt = any(
        t.get("type") == "radiation"
        and any(s in t.get("site", "").lower() for s in ["chest", "mediastinal", "thoracic", "lung"])
        for t in treatment_history
    )
    has_abdominal_pelvic_rt = any(
        t.get("type") == "radiation"
        and any(s in t.get("site", "").lower() for s in ["abdominal", "pelvic", "abd", "pelvis"])
        for t in treatment_history
    )
    has_neck_rt = any(
        t.get("type") == "radiation"
        and any(s in t.get("site", "").lower() for s in ["cranial", "craniospinal", "neck", "mediastinal"])
        for t in treatment_history
    )
    has_steroid_or_mtx = any(
        t.get("type") == "corticosteroid"
        or t.get("agent", "").lower() == "methotrexate"
        for t in treatment_history
    )
    has_cns_exposure = any(
        (t.get("type") == "radiation" and any(s in t.get("site", "").lower() for s in ["cranial", "craniospinal"]))
        or (t.get("type") == "intrathecal")
        or (t.get("agent", "").lower() in ["methotrexate", "cytarabine"] and t.get("type") == "intrathecal")
        for t in treatment_history
    )
    has_any_treatment = len(treatment_history) > 0

    # Medical alerts
    if age >= 25 and has_chest_rt:
        alerts.append(
            "Annual breast MRI now recommended (chest/mediastinal radiation + age ≥25) — COG LTFU v6.0"
        )
    if age >= 35 and has_abdominal_pelvic_rt:
        alerts.append(
            "Colonoscopy now recommended (abdominal/pelvic radiation + age ≥35) — COG LTFU v6.0"
        )
    if age >= 18 and has_neck_rt:
        alerts.append(
            "Annual thyroid ultrasound now recommended (neck/cranial radiation + age ≥18) — COG LTFU v6.0"
        )
    if age >= 18 and has_steroid_or_mtx:
        alerts.append(
            "DEXA bone density scan now recommended (corticosteroid/methotrexate exposure + age ≥18) — COG LTFU v6.0"
        )

    # Neurocognitive alerts
    if age >= 10 and has_cns_exposure:
        alerts.append(
            "Neurocognitive evaluation now recommended (cranial/craniospinal radiation or intrathecal therapy + age ≥10) — COG LTFU v6.0"
        )

    # Psychosocial alerts
    if age >= 13 and has_any_treatment:
        alerts.append(
            "Annual depression and anxiety screening recommended (PHQ-A) — COG LTFU v6.0 Psychosocial Section"
        )
    if 16 <= age <= 18 and has_any_treatment:
        alerts.append(
            "Transition readiness assessment now recommended — prepare for transfer to adult survivorship care — COG LTFU v6.0"
        )
    if age >= 18 and has_any_treatment:
        alerts.append(
            "Transfer to adult survivorship care program recommended — ensure continuity of COG LTFU follow-up plan — COG LTFU v6.0"
        )

    return alerts

app = FastAPI(title="Vigil API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def startup():
    init_db()


# ── Helpers ────────────────────────────────────────────────────────────────────

def enrich_survivor(row: dict) -> dict:
    if row is None:
        return None
    s = dict(row)
    s["treatment_history"] = json.loads(s["treatment_history"])

    conn = get_db()
    items = conn.execute(
        "SELECT * FROM screening_items WHERE survivor_id = ? ORDER BY due_date",
        (s["id"],),
    ).fetchall()
    conn.close()

    screenings = [dict(i) for i in items]
    s["screenings"] = screenings
    s["overdue_count"] = sum(1 for i in screenings if i["status"] == "overdue")
    s["upcoming_count"] = sum(1 for i in screenings if i["status"] == "upcoming")

    treatment_history = s["treatment_history"] if isinstance(s["treatment_history"], list) else []
    s["fertility_counseling"] = compute_fertility_flag(treatment_history)
    s["age_alerts"] = compute_age_alerts(s["dob"], treatment_history)

    return s


# ── Survivors ──────────────────────────────────────────────────────────────────

@app.get("/api/survivors")
def list_survivors():
    conn = get_db()
    rows = conn.execute("SELECT * FROM survivors ORDER BY name").fetchall()
    conn.close()
    survivors = [enrich_survivor(row_to_dict(r)) for r in rows]
    return {"survivors": survivors}


@app.get("/api/survivors/{survivor_id}")
def get_survivor(survivor_id: int):
    conn = get_db()
    row = conn.execute("SELECT * FROM survivors WHERE id = ?", (survivor_id,)).fetchone()
    conn.close()
    if not row:
        raise HTTPException(status_code=404, detail="Survivor not found")
    return enrich_survivor(row_to_dict(row))


@app.get("/api/overdue")
def get_overdue():
    conn = get_db()
    rows = conn.execute("SELECT * FROM survivors ORDER BY name").fetchall()
    conn.close()
    all_survivors = [enrich_survivor(row_to_dict(r)) for r in rows]
    overdue = [s for s in all_survivors if s["overdue_count"] > 0]
    return {"survivors": overdue, "total": len(overdue)}


@app.get("/api/stats")
def get_stats():
    conn = get_db()
    total_survivors = conn.execute("SELECT COUNT(*) FROM survivors").fetchone()[0]
    overdue_survivors = conn.execute(
        "SELECT COUNT(DISTINCT survivor_id) FROM screening_items WHERE status = 'overdue'"
    ).fetchone()[0]
    overdue_tests = conn.execute(
        "SELECT COUNT(*) FROM screening_items WHERE status = 'overdue'"
    ).fetchone()[0]
    upcoming_tests = conn.execute(
        "SELECT COUNT(*) FROM screening_items WHERE status = 'upcoming'"
    ).fetchone()[0]
    notifications_sent = conn.execute("SELECT COUNT(*) FROM notifications").fetchone()[0]
    conn.close()

    return {
        "total_survivors": total_survivors,
        "overdue_survivors": overdue_survivors,
        "overdue_tests": overdue_tests,
        "upcoming_tests": upcoming_tests,
        "notifications_sent": notifications_sent,
    }


# ── Schedule generation ────────────────────────────────────────────────────────

@app.post("/api/survivors/{survivor_id}/generate-schedule")
def generate_schedule(survivor_id: int):
    """Use Claude + RAG to generate a surveillance schedule and persist it."""
    conn = get_db()
    row = conn.execute("SELECT * FROM survivors WHERE id = ?", (survivor_id,)).fetchone()
    conn.close()
    if not row:
        raise HTTPException(status_code=404, detail="Survivor not found")

    survivor = row_to_dict(row)
    survivor["treatment_history"] = json.loads(survivor["treatment_history"])

    from services.rag_service import generate_schedule as rag_generate
    schedule = rag_generate(survivor)

    if not schedule:
        raise HTTPException(status_code=500, detail="Failed to generate schedule")

    conn = get_db()
    conn.execute("DELETE FROM screening_items WHERE survivor_id = ?", (survivor_id,))

    today = date.today()
    for item in schedule:
        freq = item.get("frequency_months", 12)
        from datetime import timedelta
        due = (today + timedelta(days=30)).isoformat()
        conn.execute(
            """INSERT INTO screening_items
               (survivor_id, test_name, system, frequency_months, due_date, status, rationale, guideline_ref)
               VALUES (?, ?, ?, ?, ?, 'upcoming', ?, ?)""",
            (
                survivor_id,
                item.get("test_name", ""),
                item.get("system", "General"),
                freq,
                due,
                item.get("rationale", ""),
                item.get("guideline_ref", "COG LTFU v6.0"),
            ),
        )
    conn.commit()
    conn.close()

    return {"status": "ok", "items_generated": len(schedule), "schedule": schedule}


# ── Natural language query ─────────────────────────────────────────────────────

class QueryRequest(BaseModel):
    question: str


@app.post("/api/query")
def query_cohort(body: QueryRequest):
    conn = get_db()
    rows = conn.execute("SELECT * FROM survivors ORDER BY name").fetchall()
    conn.close()
    survivors = [enrich_survivor(row_to_dict(r)) for r in rows]

    from services.rag_service import query_cohort as rag_query
    answer = rag_query(body.question, survivors)
    return {"answer": answer, "question": body.question}


# ── Notifications ──────────────────────────────────────────────────────────────

@app.post("/api/notify/{survivor_id}")
def notify_survivor(survivor_id: int):
    conn = get_db()
    row = conn.execute("SELECT * FROM survivors WHERE id = ?", (survivor_id,)).fetchone()
    conn.close()
    if not row:
        raise HTTPException(status_code=404, detail="Survivor not found")

    survivor = enrich_survivor(row_to_dict(row))
    overdue = [sc for sc in survivor["screenings"] if sc["status"] == "overdue"]

    if not overdue:
        return {"status": "skipped", "reason": "No overdue screenings"}

    recipient_email = survivor.get("guardian_email") or survivor.get("survivor_email")
    recipient_name = survivor.get("guardian_name") or survivor.get("name")

    from services.notification_service import send_overdue_reminder
    result = send_overdue_reminder(
        survivor_name=survivor["name"],
        recipient_name=recipient_name,
        recipient_email=recipient_email,
        overdue_screenings=overdue,
    )

    if result["status"] in ("sent", "skipped"):
        conn = get_db()
        conn.execute(
            """INSERT INTO notifications (survivor_id, channel, message_body, status)
               VALUES (?, 'email', ?, ?)""",
            (survivor_id, f"Overdue reminder: {len(overdue)} tests", result["status"]),
        )
        conn.commit()
        conn.close()

    return result


@app.post("/api/notify/bulk")
def notify_bulk():
    conn = get_db()
    rows = conn.execute("SELECT * FROM survivors ORDER BY name").fetchall()
    conn.close()
    survivors = [enrich_survivor(row_to_dict(r)) for r in rows]

    results = []
    for s in survivors:
        overdue = [sc for sc in s["screenings"] if sc["status"] == "overdue"]
        if not overdue:
            continue
        recipient_email = s.get("guardian_email") or s.get("survivor_email")
        recipient_name = s.get("guardian_name") or s["name"]

        from services.notification_service import send_overdue_reminder
        result = send_overdue_reminder(
            survivor_name=s["name"],
            recipient_name=recipient_name,
            recipient_email=recipient_email,
            overdue_screenings=overdue,
        )
        result["survivor_id"] = s["id"]
        result["survivor_name"] = s["name"]
        results.append(result)

        if result["status"] in ("sent", "skipped"):
            conn = get_db()
            conn.execute(
                """INSERT INTO notifications (survivor_id, channel, message_body, status)
                   VALUES (?, 'email', ?, ?)""",
                (s["id"], f"Bulk overdue reminder: {len(overdue)} tests", result["status"]),
            )
            conn.commit()
            conn.close()

    sent = sum(1 for r in results if r["status"] == "sent")
    return {"sent": sent, "total_processed": len(results), "results": results}


@app.get("/api/survivors/{survivor_id}/notifications")
def get_notifications(survivor_id: int):
    conn = get_db()
    rows = conn.execute(
        "SELECT * FROM notifications WHERE survivor_id = ? ORDER BY sent_at DESC LIMIT 20",
        (survivor_id,),
    ).fetchall()
    conn.close()
    return {"notifications": [dict(r) for r in rows]}


@app.get("/api/survivors/{survivor_id}/scp")
def download_scp(survivor_id: int):
    """Generate and return a Survivorship Care Plan PDF."""
    conn = get_db()
    row = conn.execute("SELECT * FROM survivors WHERE id = ?", (survivor_id,)).fetchone()
    conn.close()
    if not row:
        raise HTTPException(status_code=404, detail="Survivor not found")

    survivor = enrich_survivor(row_to_dict(row))

    from services.scp_service import generate_scp
    pdf_bytes = generate_scp(survivor)

    safe_name = survivor["name"].replace(" ", "_")
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="SCP_{safe_name}.pdf"'},
    )


@app.get("/health")
def health():
    return {"status": "ok"}
