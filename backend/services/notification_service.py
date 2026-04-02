"""
Notification service — email via Resend.
"""
import os
import resend
from dotenv import load_dotenv

load_dotenv()

resend.api_key = os.environ.get("RESEND_API_KEY", "")

FROM_EMAIL = "Vigil Survivorship Clinic <notifications@vigil.health>"


def _overdue_tests_html(screenings: list[dict]) -> str:
    rows = ""
    for sc in screenings:
        rows += f"""
        <tr>
            <td style="padding:8px 12px;border-bottom:1px solid #f0f0f0;">{sc['test_name']}</td>
            <td style="padding:8px 12px;border-bottom:1px solid #f0f0f0;">{sc['system']}</td>
            <td style="padding:8px 12px;border-bottom:1px solid #f0f0f0;color:#dc2626;">{sc['due_date']}</td>
        </tr>"""
    return rows


def send_overdue_reminder(
    survivor_name: str,
    recipient_name: str,
    recipient_email: str,
    overdue_screenings: list[dict],
    clinic_name: str = "Pediatric Cancer Survivorship Clinic",
    clinic_phone: str = "(555) 000-1234",
) -> dict:
    """Send an overdue screening reminder email to a guardian or survivor."""

    if not recipient_email:
        return {"status": "skipped", "reason": "No email address on file"}

    overdue_rows = _overdue_tests_html(overdue_screenings)
    test_count = len(overdue_screenings)
    test_word = "test" if test_count == 1 else "tests"

    html_body = f"""
<!DOCTYPE html>
<html>
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width,initial-scale=1">
</head>
<body style="font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif;background:#f9fafb;margin:0;padding:32px 0;">
  <table width="100%" cellpadding="0" cellspacing="0">
    <tr><td align="center">
      <table width="600" cellpadding="0" cellspacing="0" style="background:#ffffff;border-radius:8px;overflow:hidden;box-shadow:0 1px 3px rgba(0,0,0,.08);">

        <!-- Header -->
        <tr>
          <td style="background:#1e293b;padding:24px 32px;">
            <span style="color:#ffffff;font-size:20px;font-weight:700;letter-spacing:-0.3px;">Vigil</span>
            <span style="color:#94a3b8;font-size:14px;margin-left:8px;">Survivorship Care</span>
          </td>
        </tr>

        <!-- Body -->
        <tr>
          <td style="padding:32px;">
            <p style="margin:0 0 16px;font-size:16px;color:#1e293b;">Dear {recipient_name},</p>

            <p style="margin:0 0 16px;font-size:15px;color:#374151;line-height:1.6;">
              This is a reminder that <strong>{survivor_name}</strong> has <strong>{test_count} overdue {test_word}</strong>
              as part of their long-term survivorship follow-up plan based on
              <a href="https://survivorshipguidelines.org" style="color:#2563eb;">Children's Oncology Group (COG) guidelines</a>.
            </p>

            <p style="margin:0 0 12px;font-size:15px;font-weight:600;color:#1e293b;">Overdue Screenings:</p>

            <table width="100%" cellpadding="0" cellspacing="0" style="border:1px solid #e5e7eb;border-radius:6px;overflow:hidden;margin-bottom:24px;">
              <thead>
                <tr style="background:#f8fafc;">
                  <th style="padding:10px 12px;text-align:left;font-size:13px;color:#6b7280;font-weight:600;">Test</th>
                  <th style="padding:10px 12px;text-align:left;font-size:13px;color:#6b7280;font-weight:600;">System</th>
                  <th style="padding:10px 12px;text-align:left;font-size:13px;color:#6b7280;font-weight:600;">Was Due</th>
                </tr>
              </thead>
              <tbody>
                {overdue_rows}
              </tbody>
            </table>

            <p style="margin:0 0 16px;font-size:15px;color:#374151;line-height:1.6;">
              Please contact our clinic to schedule these appointments at your earliest convenience.
              Regular follow-up is important for long-term health after cancer treatment.
            </p>

            <div style="background:#f0f9ff;border:1px solid #bae6fd;border-radius:6px;padding:16px;margin-bottom:24px;">
              <p style="margin:0;font-size:14px;color:#0369a1;font-weight:600;">{clinic_name}</p>
              <p style="margin:4px 0 0;font-size:14px;color:#374151;">Phone: {clinic_phone}</p>
            </div>

            <p style="margin:0;font-size:13px;color:#9ca3af;line-height:1.6;">
              This message was sent by your survivorship care team via Vigil.
              If you have questions about these recommendations, please speak with your care coordinator.
            </p>
          </td>
        </tr>

        <!-- Footer -->
        <tr>
          <td style="background:#f8fafc;padding:16px 32px;border-top:1px solid #e5e7eb;">
            <p style="margin:0;font-size:12px;color:#9ca3af;">
              Vigil — Pediatric Cancer Survivorship Platform &nbsp;·&nbsp;
              Screening recommendations based on COG LTFU Guidelines v6.0
            </p>
          </td>
        </tr>

      </table>
    </td></tr>
  </table>
</body>
</html>
"""

    text_body = f"""Dear {recipient_name},

This is a reminder that {survivor_name} has {test_count} overdue {test_word} as part of their long-term survivorship follow-up plan.

Overdue Screenings:
""" + "\n".join(f"- {sc['test_name']} ({sc['system']}) — was due {sc['due_date']}" for sc in overdue_screenings) + f"""

Please contact our clinic to schedule these appointments.

{clinic_name}
Phone: {clinic_phone}

---
Vigil — Pediatric Cancer Survivorship Platform
Screening recommendations based on COG LTFU Guidelines v6.0
"""

    try:
        params = {
            "from": FROM_EMAIL,
            "to": [recipient_email],
            "subject": f"Action Required: {test_count} Overdue Screening {test_word.title()} for {survivor_name}",
            "html": html_body,
            "text": text_body,
        }
        response = resend.Emails.send(params)
        return {"status": "sent", "email_id": response.get("id", ""), "recipient": recipient_email}
    except Exception as e:
        return {"status": "error", "error": str(e), "recipient": recipient_email}
