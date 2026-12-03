"""SMS delivery (Africa's Talking or console) with a database audit log."""
import httpx
from app import config
from app.database import SessionLocal
from app.models import MessageLog

def normalize(phone: str) -> str:
    p = phone.strip().replace(" ", "")
    return "+254" + p[1:] if p.startswith("0") else p

def send_sms(phone: str, body: str, ref: str | None = None):
    to, status, detail = normalize(phone), "sent", "console"
    if config.SMS_PROVIDER == "africastalking":
        host = "api.sandbox.africastalking.com" if config.AT_USERNAME == "sandbox" else "api.africastalking.com"
        data = {"username": config.AT_USERNAME, "to": to, "message": body}
        if config.AT_SENDER_ID: data["from"] = config.AT_SENDER_ID
        try:
            r = httpx.post(f"https://{host}/version1/messaging", data=data, timeout=15,
                           headers={"apiKey": config.AT_API_KEY, "Accept": "application/json"})
            r.raise_for_status(); detail = r.text[:300]
        except Exception as e:
            status, detail = "failed", str(e)[:300]
    else:
        print(f"\n[SMS -> {to}] {body}\n")
    with SessionLocal() as db:
        db.add(MessageLog(ref=ref, phone=to, body=body, status=status, detail=detail)); db.commit()

def log_incoming(phone, body):
    with SessionLocal() as db:
        db.add(MessageLog(direction="in", phone=normalize(phone), body=body, status="received")); db.commit()

def confirmation_text(t):
    return (f"BRT {t['ref']} confirmed. {t['sacco']}, {t['route']}: {t['board']} to {t['alight']}, {t['date']} "
            f"{t['board_time']}. Seats {','.join(t['seats'])}. Paid KES {t['fare']}. Show this code at the gate.")

def cancellation_text(t): return f"BRT {t['ref']} cancelled. Your seats were released."
