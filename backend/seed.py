"""
Seed 20 realistic mock survivors for the Vigil demo.
Run: python seed.py
"""
import json
import sqlite3
from datetime import date, timedelta
from models import get_db, init_db

SURVIVORS = [
    {
        "name": "Aiden Ruiz",
        "dob": "2005-03-12",
        "diagnosis": "Acute Lymphoblastic Leukemia (ALL)",
        "treatment_history": [
            {"agent": "Doxorubicin", "type": "anthracycline", "cumulative_dose_mg_m2": 240},
            {"agent": "Vincristine", "type": "vinca_alkaloid"},
            {"agent": "Methotrexate", "type": "antimetabolite"},
            {"agent": "Cranial radiation", "type": "radiation", "site": "cranial", "dose_gy": 18},
        ],
        "guardian_name": "Maria Ruiz",
        "guardian_email": "demo@vigil.health",
        "survivor_email": "",
        "last_echo_months_ago": 26,
        "last_tsh_months_ago": 8,
    },
    {
        "name": "Sophia Chen",
        "dob": "2008-07-22",
        "diagnosis": "Medulloblastoma",
        "treatment_history": [
            {"agent": "Cisplatin", "type": "platinum", "cumulative_dose_mg_m2": 300},
            {"agent": "Vincristine", "type": "vinca_alkaloid"},
            {"agent": "Craniospinal radiation", "type": "radiation", "site": "craniospinal", "dose_gy": 23.4},
        ],
        "guardian_name": "James Chen",
        "guardian_email": "demo@vigil.health",
        "survivor_email": "",
        "last_echo_months_ago": 4,
        "last_tsh_months_ago": 14,
    },
    {
        "name": "Marcus Johnson",
        "dob": "2003-11-05",
        "diagnosis": "Hodgkin Lymphoma",
        "treatment_history": [
            {"agent": "Doxorubicin", "type": "anthracycline", "cumulative_dose_mg_m2": 300},
            {"agent": "Bleomycin", "type": "bleomycin"},
            {"agent": "Mediastinal radiation", "type": "radiation", "site": "mediastinal", "dose_gy": 21},
        ],
        "guardian_name": "Sandra Johnson",
        "guardian_email": "demo@vigil.health",
        "survivor_email": "demo@vigil.health",
        "last_echo_months_ago": 30,
        "last_tsh_months_ago": 5,
    },
    {
        "name": "Priya Patel",
        "dob": "2010-01-18",
        "diagnosis": "Wilms Tumor (Nephroblastoma)",
        "treatment_history": [
            {"agent": "Dactinomycin", "type": "antitumor_antibiotic"},
            {"agent": "Vincristine", "type": "vinca_alkaloid"},
            {"agent": "Abdominal radiation", "type": "radiation", "site": "abdominal", "dose_gy": 10.8},
        ],
        "guardian_name": "Raj Patel",
        "guardian_email": "demo@vigil.health",
        "survivor_email": "",
        "last_echo_months_ago": 6,
        "last_tsh_months_ago": 10,
    },
    {
        "name": "Ethan Williams",
        "dob": "2004-05-30",
        "diagnosis": "Osteosarcoma",
        "treatment_history": [
            {"agent": "Doxorubicin", "type": "anthracycline", "cumulative_dose_mg_m2": 375},
            {"agent": "Cisplatin", "type": "platinum", "cumulative_dose_mg_m2": 480},
            {"agent": "Methotrexate", "type": "antimetabolite", "cumulative_dose_mg_m2": 12000},
        ],
        "guardian_name": "Carol Williams",
        "guardian_email": "demo@vigil.health",
        "survivor_email": "demo@vigil.health",
        "last_echo_months_ago": 28,
        "last_tsh_months_ago": 3,
    },
    {
        "name": "Isabella Torres",
        "dob": "2009-09-14",
        "diagnosis": "Acute Myeloid Leukemia (AML)",
        "treatment_history": [
            {"agent": "Daunorubicin", "type": "anthracycline", "cumulative_dose_mg_m2": 180},
            {"agent": "Cytarabine", "type": "antimetabolite"},
            {"agent": "Etoposide", "type": "epipodophyllotoxin"},
        ],
        "guardian_name": "Luis Torres",
        "guardian_email": "demo@vigil.health",
        "survivor_email": "",
        "last_echo_months_ago": 16,
        "last_tsh_months_ago": 7,
    },
    {
        "name": "Noah Kim",
        "dob": "2006-04-03",
        "diagnosis": "Ewing Sarcoma",
        "treatment_history": [
            {"agent": "Doxorubicin", "type": "anthracycline", "cumulative_dose_mg_m2": 375},
            {"agent": "Cyclophosphamide", "type": "alkylating_agent"},
            {"agent": "Ifosfamide", "type": "alkylating_agent"},
            {"agent": "Pelvic radiation", "type": "radiation", "site": "pelvic", "dose_gy": 45},
        ],
        "guardian_name": "Ji-Young Kim",
        "guardian_email": "demo@vigil.health",
        "survivor_email": "demo@vigil.health",
        "last_echo_months_ago": 22,
        "last_tsh_months_ago": 11,
    },
    {
        "name": "Olivia Brown",
        "dob": "2011-12-08",
        "diagnosis": "Neuroblastoma (Stage IV)",
        "treatment_history": [
            {"agent": "Carboplatin", "type": "platinum", "cumulative_dose_mg_m2": 1750},
            {"agent": "Cyclophosphamide", "type": "alkylating_agent"},
            {"agent": "Doxorubicin", "type": "anthracycline", "cumulative_dose_mg_m2": 120},
            {"agent": "Abdominal radiation", "type": "radiation", "site": "abdominal", "dose_gy": 21.6},
        ],
        "guardian_name": "Daniel Brown",
        "guardian_email": "demo@vigil.health",
        "survivor_email": "",
        "last_echo_months_ago": 3,
        "last_tsh_months_ago": 9,
    },
    {
        "name": "Liam Garcia",
        "dob": "2007-08-19",
        "diagnosis": "Non-Hodgkin Lymphoma (Burkitt)",
        "treatment_history": [
            {"agent": "Methotrexate", "type": "antimetabolite"},
            {"agent": "Cyclophosphamide", "type": "alkylating_agent"},
            {"agent": "Doxorubicin", "type": "anthracycline", "cumulative_dose_mg_m2": 200},
            {"agent": "Cranial radiation", "type": "radiation", "site": "cranial", "dose_gy": 12},
        ],
        "guardian_name": "Elena Garcia",
        "guardian_email": "demo@vigil.health",
        "survivor_email": "",
        "last_echo_months_ago": 19,
        "last_tsh_months_ago": 13,
    },
    {
        "name": "Ava Martinez",
        "dob": "2012-02-25",
        "diagnosis": "Retinoblastoma",
        "treatment_history": [
            {"agent": "Carboplatin", "type": "platinum", "cumulative_dose_mg_m2": 1400},
            {"agent": "Vincristine", "type": "vinca_alkaloid"},
            {"agent": "Etoposide", "type": "epipodophyllotoxin"},
            {"agent": "Orbital radiation", "type": "radiation", "site": "orbital", "dose_gy": 45},
        ],
        "guardian_name": "Carlos Martinez",
        "guardian_email": "demo@vigil.health",
        "survivor_email": "",
        "last_echo_months_ago": 5,
        "last_tsh_months_ago": 15,
    },
    {
        "name": "Jackson Lee",
        "dob": "2005-10-11",
        "diagnosis": "Rhabdomyosarcoma",
        "treatment_history": [
            {"agent": "Vincristine", "type": "vinca_alkaloid"},
            {"agent": "Actinomycin-D", "type": "antitumor_antibiotic"},
            {"agent": "Cyclophosphamide", "type": "alkylating_agent"},
            {"agent": "Pelvic radiation", "type": "radiation", "site": "pelvic", "dose_gy": 41.4},
        ],
        "guardian_name": "Susan Lee",
        "guardian_email": "demo@vigil.health",
        "survivor_email": "demo@vigil.health",
        "last_echo_months_ago": 32,
        "last_tsh_months_ago": 6,
    },
    {
        "name": "Emma Davis",
        "dob": "2009-06-17",
        "diagnosis": "Acute Lymphoblastic Leukemia (ALL)",
        "treatment_history": [
            {"agent": "Doxorubicin", "type": "anthracycline", "cumulative_dose_mg_m2": 180},
            {"agent": "Vincristine", "type": "vinca_alkaloid"},
            {"agent": "Methotrexate", "type": "antimetabolite"},
        ],
        "guardian_name": "Kevin Davis",
        "guardian_email": "demo@vigil.health",
        "survivor_email": "",
        "last_echo_months_ago": 10,
        "last_tsh_months_ago": 4,
    },
    {
        "name": "William Anderson",
        "dob": "2006-01-29",
        "diagnosis": "Hodgkin Lymphoma",
        "treatment_history": [
            {"agent": "Doxorubicin", "type": "anthracycline", "cumulative_dose_mg_m2": 250},
            {"agent": "Bleomycin", "type": "bleomycin"},
            {"agent": "Mediastinal radiation", "type": "radiation", "site": "mediastinal", "dose_gy": 30},
        ],
        "guardian_name": "Patricia Anderson",
        "guardian_email": "demo@vigil.health",
        "survivor_email": "demo@vigil.health",
        "last_echo_months_ago": 27,
        "last_tsh_months_ago": 18,
    },
    {
        "name": "Mia Thompson",
        "dob": "2010-11-04",
        "diagnosis": "Brain Tumor (Astrocytoma Grade III)",
        "treatment_history": [
            {"agent": "Temozolomide", "type": "alkylating_agent"},
            {"agent": "Cranial radiation", "type": "radiation", "site": "cranial", "dose_gy": 54},
            {"agent": "Carboplatin", "type": "platinum", "cumulative_dose_mg_m2": 1200},
        ],
        "guardian_name": "Thomas Thompson",
        "guardian_email": "demo@vigil.health",
        "survivor_email": "",
        "last_echo_months_ago": 7,
        "last_tsh_months_ago": 20,
    },
    {
        "name": "James Wilson",
        "dob": "2003-07-08",
        "diagnosis": "Testicular Germ Cell Tumor",
        "treatment_history": [
            {"agent": "Bleomycin", "type": "bleomycin"},
            {"agent": "Etoposide", "type": "epipodophyllotoxin"},
            {"agent": "Cisplatin", "type": "platinum", "cumulative_dose_mg_m2": 400},
        ],
        "guardian_name": "Barbara Wilson",
        "guardian_email": "demo@vigil.health",
        "survivor_email": "demo@vigil.health",
        "last_echo_months_ago": 11,
        "last_tsh_months_ago": 2,
    },
    {
        "name": "Charlotte Harris",
        "dob": "2008-04-21",
        "diagnosis": "Hepatoblastoma",
        "treatment_history": [
            {"agent": "Cisplatin", "type": "platinum", "cumulative_dose_mg_m2": 600},
            {"agent": "Doxorubicin", "type": "anthracycline", "cumulative_dose_mg_m2": 300},
        ],
        "guardian_name": "Robert Harris",
        "guardian_email": "demo@vigil.health",
        "survivor_email": "",
        "last_echo_months_ago": 25,
        "last_tsh_months_ago": 8,
    },
    {
        "name": "Benjamin Clark",
        "dob": "2004-09-16",
        "diagnosis": "Medulloblastoma (WNT subgroup)",
        "treatment_history": [
            {"agent": "Cisplatin", "type": "platinum", "cumulative_dose_mg_m2": 240},
            {"agent": "Vincristine", "type": "vinca_alkaloid"},
            {"agent": "Craniospinal radiation", "type": "radiation", "site": "craniospinal", "dose_gy": 18},
        ],
        "guardian_name": "Nancy Clark",
        "guardian_email": "demo@vigil.health",
        "survivor_email": "demo@vigil.health",
        "last_echo_months_ago": 36,
        "last_tsh_months_ago": 22,
    },
    {
        "name": "Amelia Lewis",
        "dob": "2011-03-30",
        "diagnosis": "Acute Lymphoblastic Leukemia (ALL)",
        "treatment_history": [
            {"agent": "Doxorubicin", "type": "anthracycline", "cumulative_dose_mg_m2": 300},
            {"agent": "Vincristine", "type": "vinca_alkaloid"},
            {"agent": "Methotrexate", "type": "antimetabolite"},
            {"agent": "Mercaptopurine", "type": "antimetabolite"},
        ],
        "guardian_name": "George Lewis",
        "guardian_email": "demo@vigil.health",
        "survivor_email": "",
        "last_echo_months_ago": 13,
        "last_tsh_months_ago": 5,
    },
    {
        "name": "Henry Robinson",
        "dob": "2006-12-03",
        "diagnosis": "Clear Cell Sarcoma of Kidney",
        "treatment_history": [
            {"agent": "Doxorubicin", "type": "anthracycline", "cumulative_dose_mg_m2": 450},
            {"agent": "Vincristine", "type": "vinca_alkaloid"},
            {"agent": "Cyclophosphamide", "type": "alkylating_agent"},
            {"agent": "Abdominal radiation", "type": "radiation", "site": "abdominal", "dose_gy": 10.8},
        ],
        "guardian_name": "Linda Robinson",
        "guardian_email": "demo@vigil.health",
        "survivor_email": "demo@vigil.health",
        "last_echo_months_ago": 29,
        "last_tsh_months_ago": 16,
    },
    {
        "name": "Luna Scott",
        "dob": "2013-08-07",
        "diagnosis": "Langerhans Cell Histiocytosis",
        "treatment_history": [
            {"agent": "Vinblastine", "type": "vinca_alkaloid"},
            {"agent": "Prednisone", "type": "corticosteroid"},
            {"agent": "Methotrexate", "type": "antimetabolite"},
        ],
        "guardian_name": "Michael Scott",
        "guardian_email": "demo@vigil.health",
        "survivor_email": "",
        "last_echo_months_ago": 2,
        "last_tsh_months_ago": 3,
    },
]


def compute_status(last_months_ago: int, frequency_months: int) -> str:
    if last_months_ago > frequency_months:
        return "overdue"
    elif last_months_ago > frequency_months * 0.75:
        return "upcoming"
    return "current"


def months_ago_to_date(months: int) -> str:
    d = date.today() - timedelta(days=months * 30)
    return d.isoformat()


def next_due_date(last_months_ago: int, frequency_months: int) -> str:
    last = date.today() - timedelta(days=last_months_ago * 30)
    due = last + timedelta(days=frequency_months * 30)
    return due.isoformat()


def seed():
    init_db()
    conn = get_db()

    # Clear existing data
    conn.execute("DELETE FROM notifications")
    conn.execute("DELETE FROM screening_items")
    conn.execute("DELETE FROM survivors")
    conn.execute("DELETE FROM sqlite_sequence WHERE name IN ('survivors','screening_items','notifications')")

    for s in SURVIVORS:
        treatments = s["treatment_history"]
        last_echo = s["last_echo_months_ago"]
        last_tsh = s["last_tsh_months_ago"]

        cursor = conn.execute(
            """INSERT INTO survivors (name, dob, diagnosis, treatment_history, guardian_name, guardian_email, survivor_email)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (
                s["name"],
                s["dob"],
                s["diagnosis"],
                json.dumps(treatments),
                s["guardian_name"],
                s["guardian_email"],
                s.get("survivor_email", ""),
            ),
        )
        sid = cursor.lastrowid

        has_anthracycline = any(t["type"] == "anthracycline" for t in treatments)
        has_cranial_rt = any(t["type"] == "radiation" and "cranial" in t.get("site", "") for t in treatments)
        has_craniospinal_rt = any(t["type"] == "radiation" and "craniospinal" in t.get("site", "") for t in treatments)
        has_bleomycin = any(t["type"] == "bleomycin" for t in treatments)
        has_platinum = any(t["type"] == "platinum" for t in treatments)
        has_mediastinal_rt = any(t["type"] == "radiation" and "mediastinal" in t.get("site", "") for t in treatments)

        screenings = []

        if has_anthracycline or has_mediastinal_rt:
            freq = 12 if has_anthracycline else 24
            screenings.append({
                "test_name": "Echocardiogram",
                "system": "Cardiac",
                "frequency_months": freq,
                "last_months_ago": last_echo,
                "rationale": "Monitoring for anthracycline/radiation-induced cardiomyopathy",
                "guideline_ref": "COG LTFU v6.0 — Cardiac Section",
            })
            screenings.append({
                "test_name": "Blood Pressure Check",
                "system": "Cardiac",
                "frequency_months": 12,
                "last_months_ago": max(0, last_echo - 3),
                "rationale": "Cardiovascular risk monitoring",
                "guideline_ref": "COG LTFU v6.0 — Cardiac Section",
            })

        if has_cranial_rt or has_craniospinal_rt:
            screenings.append({
                "test_name": "TSH (Thyroid Stimulating Hormone)",
                "system": "Endocrine",
                "frequency_months": 12,
                "last_months_ago": last_tsh,
                "rationale": "Monitoring for radiation-induced hypothyroidism",
                "guideline_ref": "COG LTFU v6.0 — Endocrine Section",
            })
            screenings.append({
                "test_name": "Growth Hormone Assessment",
                "system": "Endocrine",
                "frequency_months": 12,
                "last_months_ago": last_tsh + 2,
                "rationale": "Cranial radiation can cause GH deficiency",
                "guideline_ref": "COG LTFU v6.0 — Endocrine Section",
            })
            screenings.append({
                "test_name": "Neurocognitive Evaluation",
                "system": "Neurological",
                "frequency_months": 24,
                "last_months_ago": last_echo + 4,
                "rationale": "Cranial radiation associated with cognitive late effects",
                "guideline_ref": "COG LTFU v6.0 — Neurological Section",
            })

        if has_bleomycin:
            screenings.append({
                "test_name": "Pulmonary Function Tests (PFTs)",
                "system": "Pulmonary",
                "frequency_months": 12,
                "last_months_ago": last_tsh + 1,
                "rationale": "Bleomycin-associated pulmonary toxicity monitoring",
                "guideline_ref": "COG LTFU v6.0 — Pulmonary Section",
            })

        if has_platinum:
            screenings.append({
                "test_name": "Audiogram (Hearing Test)",
                "system": "Sensory",
                "frequency_months": 12,
                "last_months_ago": last_echo - 2,
                "rationale": "Platinum agents cause sensorineural hearing loss",
                "guideline_ref": "COG LTFU v6.0 — Sensory Section",
            })
            screenings.append({
                "test_name": "Serum Creatinine / GFR",
                "system": "Urinary",
                "frequency_months": 12,
                "last_months_ago": last_tsh,
                "rationale": "Platinum-induced nephrotoxicity monitoring",
                "guideline_ref": "COG LTFU v6.0 — Urinary Section",
            })

        # Annual general screening for all
        screenings.append({
            "test_name": "Complete Blood Count (CBC)",
            "system": "General",
            "frequency_months": 12,
            "last_months_ago": last_tsh - 1,
            "rationale": "Annual health surveillance for all survivors",
            "guideline_ref": "COG LTFU v6.0 — General Section",
        })

        for sc in screenings:
            lma = sc["last_months_ago"]
            freq = sc["frequency_months"]
            status = compute_status(lma, freq)
            last_date = months_ago_to_date(lma)
            due_date = next_due_date(lma, freq)

            conn.execute(
                """INSERT INTO screening_items
                   (survivor_id, test_name, system, frequency_months, due_date, last_completed, status, rationale, guideline_ref)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (sid, sc["test_name"], sc["system"], freq, due_date, last_date, status, sc["rationale"], sc["guideline_ref"]),
            )

    conn.commit()
    conn.close()
    print(f"Seeded {len(SURVIVORS)} survivors.")


if __name__ == "__main__":
    seed()
