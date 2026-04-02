"""
Generates a Survivorship Care Plan (SCP) PDF for a given survivor.
Uses reportlab for pure-Python PDF generation.
"""
import io
from datetime import date as _date
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable, KeepTogether
)
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_RIGHT

# Brand colours
INDIGO = colors.HexColor("#4f46e5")
INDIGO_LIGHT = colors.HexColor("#eef2ff")
INDIGO_MID = colors.HexColor("#818cf8")
NAVY = colors.HexColor("#1c2b5e")
SLATE = colors.HexColor("#64748b")
SLATE_LIGHT = colors.HexColor("#f8fafc")
RED_LIGHT = colors.HexColor("#fff1f2")
RED = colors.HexColor("#e11d48")
AMBER_LIGHT = colors.HexColor("#fffbeb")
AMBER = colors.HexColor("#d97706")
WHITE = colors.white
BLACK = colors.HexColor("#1e293b")


def _age(dob_str: str) -> int:
    dob = _date.fromisoformat(dob_str)
    today = _date.today()
    return today.year - dob.year - ((today.month, today.day) < (dob.month, dob.day))


def _fmt(d: str | None) -> str:
    if not d:
        return "—"
    try:
        return _date.fromisoformat(d[:10]).strftime("%b %d, %Y")
    except Exception:
        return d


def generate_scp(survivor: dict) -> bytes:
    """Return PDF bytes for the given enriched survivor dict."""
    buf = io.BytesIO()
    doc = SimpleDocTemplate(
        buf,
        pagesize=letter,
        leftMargin=0.65 * inch,
        rightMargin=0.65 * inch,
        topMargin=0.5 * inch,
        bottomMargin=0.65 * inch,
    )

    W = letter[0] - 1.3 * inch  # usable width

    styles = getSampleStyleSheet()

    # Custom paragraph styles
    def style(name, **kwargs):
        base = kwargs.pop("parent", "Normal")
        s = ParagraphStyle(name, parent=styles[base], **kwargs)
        return s

    S_heading = style("heading", fontSize=10, textColor=WHITE, fontName="Helvetica-Bold", leading=14)
    S_sub = style("sub", fontSize=8, textColor=colors.HexColor("#c7d2fe"), fontName="Helvetica", leading=11)
    S_label = style("label", fontSize=7.5, textColor=SLATE, fontName="Helvetica-Bold", leading=10, spaceAfter=1)
    S_value = style("value", fontSize=9, textColor=BLACK, fontName="Helvetica", leading=12)
    S_section = style("section", fontSize=8.5, textColor=INDIGO, fontName="Helvetica-Bold",
                      leading=11, spaceBefore=14, spaceAfter=4, textTransform="uppercase",
                      tracking=1)
    S_body = style("body", fontSize=8.5, textColor=BLACK, fontName="Helvetica", leading=12)
    S_alert_title = style("alert_title", fontSize=8.5, fontName="Helvetica-Bold", leading=12)
    S_alert_body = style("alert_body", fontSize=8, fontName="Helvetica", leading=11)
    S_footer = style("footer", fontSize=7.5, textColor=SLATE, fontName="Helvetica",
                     leading=10, alignment=TA_CENTER)

    story = []

    # ── HEADER ────────────────────────────────────────────────────────────────
    header_data = [[
        Paragraph("Vigil", S_heading),
        Paragraph("Survivorship Care Plan", style("h_right", fontSize=10, textColor=WHITE,
                                                   fontName="Helvetica-Bold", leading=14, alignment=TA_RIGHT)),
    ]]
    header_sub = [[
        Paragraph("Pediatric Cancer Survivorship Platform", S_sub),
        Paragraph(f"Generated {_date.today().strftime('%B %d, %Y')}", style(
            "h_sub_r", fontSize=8, textColor=colors.HexColor("#c7d2fe"),
            fontName="Helvetica", leading=11, alignment=TA_RIGHT)),
    ]]
    header_table = Table(
        header_data + header_sub,
        colWidths=[W * 0.5, W * 0.5],
        rowHeights=[18, 14],
    )
    header_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), INDIGO),
        ("LEFTPADDING", (0, 0), (-1, -1), 14),
        ("RIGHTPADDING", (0, 0), (-1, -1), 14),
        ("TOPPADDING", (0, 0), (-1, 0), 14),
        ("BOTTOMPADDING", (0, -1), (-1, -1), 14),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
    ]))
    story.append(header_table)
    story.append(Spacer(1, 10))

    # ── PATIENT INFO BOX ──────────────────────────────────────────────────────
    age = _age(survivor["dob"])
    info_rows = [
        [
            _label_val("Name", survivor["name"], W * 0.4),
            _label_val("Date of Birth", _fmt(survivor["dob"]), W * 0.3),
            _label_val("Age", str(age), W * 0.3),
        ],
        [
            _label_val("Diagnosis", survivor["diagnosis"], W * 0.4),
            _label_val("Vigil ID", f"#{survivor['id']:04d}", W * 0.3),
            _label_val("Guardian", survivor.get("guardian_name") or "—", W * 0.3),
        ],
    ]
    info_table = Table(info_rows, colWidths=[W * 0.4, W * 0.3, W * 0.3])
    info_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), INDIGO_LIGHT),
        ("BOX", (0, 0), (-1, -1), 0.5, INDIGO_MID),
        ("ROWBACKGROUNDS", (0, 0), (-1, -1), [INDIGO_LIGHT, WHITE]),
        ("LEFTPADDING", (0, 0), (-1, -1), 10),
        ("RIGHTPADDING", (0, 0), (-1, -1), 10),
        ("TOPPADDING", (0, 0), (-1, -1), 8),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
    ]))
    story.append(info_table)
    story.append(Spacer(1, 10))

    # ── TREATMENT HISTORY ─────────────────────────────────────────────────────
    story.append(Paragraph("Treatment History", S_section))
    story.append(HRFlowable(width=W, thickness=0.5, color=INDIGO_MID, spaceAfter=6))

    tx_header = [
        [
            Paragraph("Agent / Therapy", style("th", fontSize=8, fontName="Helvetica-Bold", textColor=SLATE, leading=10)),
            Paragraph("Category", style("th", fontSize=8, fontName="Helvetica-Bold", textColor=SLATE, leading=10)),
            Paragraph("Details", style("th", fontSize=8, fontName="Helvetica-Bold", textColor=SLATE, leading=10)),
        ]
    ]
    tx_rows = []
    for t in survivor.get("treatment_history", []):
        details_parts = []
        if t.get("cumulative_dose_mg_m2"):
            details_parts.append(f"{t['cumulative_dose_mg_m2']} mg/m²")
        if t.get("site"):
            details_parts.append(t["site"].title())
        if t.get("dose_gy"):
            details_parts.append(f"{t['dose_gy']} Gy")
        tx_rows.append([
            Paragraph(t.get("agent", "—"), S_body),
            Paragraph(t.get("type", "—").replace("_", " ").title(), S_body),
            Paragraph(", ".join(details_parts) if details_parts else "—", S_body),
        ])
    if not tx_rows:
        tx_rows = [[Paragraph("No treatment history recorded.", S_body), "", ""]]

    tx_table = Table(tx_header + tx_rows, colWidths=[W * 0.38, W * 0.3, W * 0.32])
    tx_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), SLATE_LIGHT),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [WHITE, SLATE_LIGHT]),
        ("BOX", (0, 0), (-1, -1), 0.4, colors.HexColor("#e2e8f0")),
        ("INNERGRID", (0, 0), (-1, -1), 0.3, colors.HexColor("#f1f5f9")),
        ("LEFTPADDING", (0, 0), (-1, -1), 8),
        ("RIGHTPADDING", (0, 0), (-1, -1), 8),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
    ]))
    story.append(tx_table)
    story.append(Spacer(1, 8))

    # ── CLINICAL ALERTS ───────────────────────────────────────────────────────
    fertility = survivor.get("fertility_counseling", False)
    age_alerts = survivor.get("age_alerts", [])

    if fertility or age_alerts:
        story.append(Paragraph("Clinical Alerts", S_section))
        story.append(HRFlowable(width=W, thickness=0.5, color=INDIGO_MID, spaceAfter=6))

    if fertility:
        alert = Table(
            [[
                Paragraph("Fertility Counseling Indicated", style("at_f", fontSize=8.5, fontName="Helvetica-Bold",
                                                                    textColor=AMBER, leading=12)),
                Paragraph(
                    "Treatment history includes agents or radiation sites associated with gonadotoxicity "
                    "(alkylating agents, pelvic/abdominal/craniospinal radiation). "
                    "Referral to a reproductive endocrinologist or fertility counseling is recommended per COG LTFU v6.0.",
                    style("ab_f", fontSize=8, fontName="Helvetica", textColor=BLACK, leading=11),
                ),
            ]],
            colWidths=[W * 0.35, W * 0.65],
        )
        alert.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, -1), AMBER_LIGHT),
            ("BOX", (0, 0), (-1, -1), 0.5, AMBER),
            ("LEFTPADDING", (0, 0), (-1, -1), 10),
            ("RIGHTPADDING", (0, 0), (-1, -1), 10),
            ("TOPPADDING", (0, 0), (-1, -1), 8),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ]))
        story.append(alert)
        story.append(Spacer(1, 6))

    for aa in age_alerts:
        alert = Table(
            [[Paragraph(f"Age-Triggered Alert: {aa}", style("at_a", fontSize=8.5, fontName="Helvetica-Bold",
                                                              textColor=INDIGO, leading=12))]],
            colWidths=[W],
        )
        alert.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, -1), INDIGO_LIGHT),
            ("BOX", (0, 0), (-1, -1), 0.5, INDIGO_MID),
            ("LEFTPADDING", (0, 0), (-1, -1), 10),
            ("RIGHTPADDING", (0, 0), (-1, -1), 10),
            ("TOPPADDING", (0, 0), (-1, -1), 7),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
        ]))
        story.append(alert)
        story.append(Spacer(1, 4))

    if fertility or age_alerts:
        story.append(Spacer(1, 4))

    # ── SURVEILLANCE SCHEDULE ─────────────────────────────────────────────────
    story.append(Paragraph("Recommended Surveillance Schedule", S_section))
    story.append(HRFlowable(width=W, thickness=0.5, color=INDIGO_MID, spaceAfter=6))

    sc_header = [[
        Paragraph(h, style(f"th_{i}", fontSize=7.5, fontName="Helvetica-Bold", textColor=SLATE, leading=10))
        for i, h in enumerate(["Test", "System", "Every", "Status", "Last Done", "Due", "Rationale"])
    ]]
    sc_rows = []
    STATUS_COLOR = {"overdue": RED, "upcoming": AMBER, "current": colors.HexColor("#16a34a")}
    STATUS_BG = {
        "overdue": colors.HexColor("#fff1f2"),
        "upcoming": colors.HexColor("#fffbeb"),
        "current": colors.HexColor("#f0fdf4"),
    }

    screenings = sorted(
        survivor.get("screenings", []),
        key=lambda x: ({"overdue": 0, "upcoming": 1, "current": 2}.get(x.get("status", "current"), 3), x.get("test_name", "")),
    )

    for sc in screenings:
        status = sc.get("status", "current")
        sc_rows.append([
            Paragraph(sc.get("test_name", ""), style("sc_n", fontSize=8, fontName="Helvetica-Bold",
                                                       textColor=BLACK, leading=11)),
            Paragraph(sc.get("system", ""), style("sc_s", fontSize=7.5, fontName="Helvetica",
                                                    textColor=SLATE, leading=11)),
            Paragraph(f"{sc.get('frequency_months', '?')}mo", style("sc_f", fontSize=7.5, fontName="Helvetica",
                                                                      textColor=SLATE, leading=11)),
            Paragraph(status.title(), style("sc_st", fontSize=7.5, fontName="Helvetica-Bold",
                                             textColor=STATUS_COLOR.get(status, SLATE), leading=11)),
            Paragraph(_fmt(sc.get("last_completed")), style("sc_l", fontSize=7.5, fontName="Helvetica",
                                                              textColor=SLATE, leading=11)),
            Paragraph(_fmt(sc.get("due_date")), style("sc_d", fontSize=7.5, fontName="Helvetica-Bold",
                                                        textColor=STATUS_COLOR.get(status, BLACK), leading=11)),
            Paragraph(sc.get("rationale", "")[:120], style("sc_r", fontSize=7, fontName="Helvetica",
                                                             textColor=SLATE, leading=10)),
        ])

    if not sc_rows:
        sc_rows = [[Paragraph("No surveillance schedule generated yet. Use Vigil to generate one.", S_body)] + [""] * 6]

    sc_table = Table(
        sc_header + sc_rows,
        colWidths=[W * 0.17, W * 0.10, W * 0.06, W * 0.08, W * 0.12, W * 0.12, W * 0.35],
        repeatRows=1,
    )
    row_styles = [
        ("BACKGROUND", (0, 0), (-1, 0), SLATE_LIGHT),
        ("BOX", (0, 0), (-1, -1), 0.4, colors.HexColor("#e2e8f0")),
        ("INNERGRID", (0, 0), (-1, -1), 0.3, colors.HexColor("#f1f5f9")),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
    ]
    for i, sc in enumerate(screenings, start=1):
        status = sc.get("status", "current")
        if status in STATUS_BG:
            row_styles.append(("BACKGROUND", (0, i), (-1, i), STATUS_BG[status]))

    sc_table.setStyle(TableStyle(row_styles))
    story.append(sc_table)

    # ── FOOTER ────────────────────────────────────────────────────────────────
    story.append(Spacer(1, 16))
    story.append(HRFlowable(width=W, thickness=0.4, color=colors.HexColor("#e2e8f0"), spaceAfter=6))
    story.append(Paragraph(
        "This Survivorship Care Plan was generated by Vigil — Pediatric Cancer Survivorship Platform. "
        "All screening recommendations are based on the Children's Oncology Group (COG) Long-Term Follow-Up (LTFU) Guidelines v6.0. "
        "This document is intended as a clinical reference tool and does not replace the judgment of the treating physician.",
        S_footer,
    ))
    story.append(Paragraph(
        "COG Survivorship Guidelines: survivorshipguidelines.org",
        style("footer_link", fontSize=7.5, textColor=INDIGO, fontName="Helvetica",
              leading=10, alignment=TA_CENTER, spaceBefore=3),
    ))

    doc.build(story)
    return buf.getvalue()


def _label_val(label: str, value: str, width: float):
    """Helper to create a stacked label+value for info grid table cells (returns a list)."""
    s_label = ParagraphStyle("lbl", fontSize=7, textColor=colors.HexColor("#94a3b8"),
                              fontName="Helvetica-Bold", leading=9, spaceAfter=1)
    s_val = ParagraphStyle("val", fontSize=9, textColor=colors.HexColor("#1e293b"),
                            fontName="Helvetica-Bold", leading=12)
    return [Paragraph(label.upper(), s_label), Paragraph(value or "—", s_val)]
