"""Brevo (formerly Sendinblue) transactional email service for daily mission reminders.

Uses Brevo's HTTPS REST API (POST https://api.brevo.com/v3/smtp/email) with zero extra dependencies.
Configure in .env:
    BREVO_API_KEY=xkeysib-...
    BREVO_SENDER_EMAIL=you@yourdomain.com
    BREVO_SENDER_NAME=CodeVerse
    APP_URL=http://127.0.0.1:8000
"""

import html
import json
import os
import urllib.error
import urllib.request

from .mongo import _load_dotenv

_load_dotenv()

BREVO_ENDPOINT = "https://api.brevo.com/v3/smtp/email"


def is_configured():
    return bool(os.getenv("BREVO_API_KEY", "").strip() and os.getenv("BREVO_SENDER_EMAIL", "").strip())


def config_status():
    return {
        "provider": "brevo",
        "configured": is_configured(),
        "has_api_key": bool(os.getenv("BREVO_API_KEY", "").strip()),
        "sender_email": os.getenv("BREVO_SENDER_EMAIL", "").strip(),
        "sender_name": os.getenv("BREVO_SENDER_NAME", "CodeVerse").strip(),
        "app_url": os.getenv("APP_URL", "http://127.0.0.1:8000").strip().rstrip("/"),
    }


def build_reminder_email(nickname, completed_count, total_count, next_mission):
    app_url = os.getenv("APP_URL", "http://127.0.0.1:8000").strip().rstrip("/")
    safe_name = html.escape(nickname or "Explorer")
    if next_mission:
        m_title = html.escape(next_mission["title"])
        m_concept = html.escape(next_mission["concept"])
        m_world = html.escape(next_mission["world"].upper())
        m_xp = int(next_mission.get("xp", 50))
        m_url = f"{app_url}/#mission/{next_mission['id']}"
        subject = f"Your mission '{next_mission['title']}' is waiting in CodeVerse"
        next_block = (
            f'<div style="background:#13202a;border:1px solid #b7ef84;border-radius:12px;padding:16px;margin:18px 0;">'
            f'<div style="color:#b7ef84;font-size:11px;font-weight:700;letter-spacing:0.08em;text-transform:uppercase;">'
            f'NEXT INCOMPLETE MISSION · {m_world}</div>'
            f'<div style="font-size:20px;font-weight:700;color:#ffffff;margin:6px 0;">{m_title}</div>'
            f'<div style="color:#b8c7d4;font-size:14px;">Topic: {m_concept} · Reward: {m_xp} XP</div>'
            f'</div>'
            f'<a href="{m_url}" style="display:inline-block;background:#b7ef84;color:#0b111a;font-weight:700;'
            f'text-decoration:none;padding:12px 22px;border-radius:10px;font-size:15px;">Continue Mission →</a>'
        )
        plain = (
            f"Hi {nickname},\n\n"
            f"Your daily CodeVerse reminder: you have completed {completed_count}/{total_count} missions.\n"
            f"Your next incomplete mission is '{next_mission['title']}' ({m_world} · {next_mission['concept']}, {m_xp} XP).\n\n"
            f"Continue here: {m_url}\n"
        )
    else:
        subject = "Amazing work! You cleared all CodeVerse missions"
        m_url = f"{app_url}/#practice"
        next_block = (
            f'<p style="color:#eaf5df;font-size:15px;">You have completed all {total_count} playable missions! '
            f'Visit the Practice Arena to keep sharpening your skills.</p>'
            f'<a href="{m_url}" style="display:inline-block;background:#b7ef84;color:#0b111a;font-weight:700;'
            f'text-decoration:none;padding:12px 22px;border-radius:10px;font-size:15px;">Open Practice Arena →</a>'
        )
        plain = f"Hi {nickname},\n\nYou cleared all {total_count} missions! Practice here: {m_url}\n"

    html_body = (
        f'<div style="background:#0b111a;color:#eaf5df;font-family:system-ui,-apple-system,sans-serif;'
        f'padding:28px;border-radius:14px;max-width:560px;margin:0 auto;">'
        f'<div style="font-size:18px;font-weight:800;color:#b7ef84;margin-bottom:14px;">CodeVerse</div>'
        f'<h2 style="margin:0 0 10px;color:#ffffff;">Hi {safe_name}, your mission is not completed yet!</h2>'
        f'<p style="color:#c8d5e0;font-size:15px;line-height:1.5;margin:0 0 12px;">'
        f'You have completed <strong style="color:#b7ef84;">{completed_count} / {total_count}</strong> missions. '
        f'Even 10 minutes today keeps your coding streak alive!</p>'
        f'{next_block}'
        f'<p style="color:#7d8f9f;font-size:12px;margin-top:24px;">'
        f'You can update or turn off daily reminders anytime in CodeVerse → Player Profile / Settings.</p>'
        f'</div>'
    )
    return subject, html_body, plain


def send_email(to_email, to_name, subject, html_body, text_body=""):
    api_key = os.getenv("BREVO_API_KEY", "").strip()
    sender_email = os.getenv("BREVO_SENDER_EMAIL", "").strip()
    sender_name = os.getenv("BREVO_SENDER_NAME", "CodeVerse").strip()

    if not api_key or not sender_email:
        return {
            "sent": False,
            "configured": False,
            "provider": "brevo",
            "message": "Set BREVO_API_KEY and BREVO_SENDER_EMAIL in .env to deliver live emails via Brevo.",
            "preview": {
                "to": to_email,
                "subject": subject,
                "text": text_body,
            },
        }

    payload = {
        "sender": {"name": sender_name, "email": sender_email},
        "to": [{"email": to_email, "name": to_name or "Explorer"}],
        "subject": subject,
        "htmlContent": html_body,
        "textContent": text_body or subject,
    }
    req = urllib.request.Request(
        BREVO_ENDPOINT,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "accept": "application/json",
            "content-type": "application/json",
            "api-key": api_key,
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=12) as resp:
            data = json.loads(resp.read().decode("utf-8") or "{}")
            return {
                "sent": True,
                "configured": True,
                "provider": "brevo",
                "message_id": data.get("messageId"),
                "message": f"Reminder email sent to {to_email} via Brevo.",
            }
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", errors="ignore")
        return {
            "sent": False,
            "configured": True,
            "provider": "brevo",
            "status": e.code,
            "message": f"Brevo API rejected the request ({e.code}): {body[:200]}",
        }
    except Exception as e:
        return {
            "sent": False,
            "configured": True,
            "provider": "brevo",
            "message": f"Could not reach Brevo API: {e}",
        }
