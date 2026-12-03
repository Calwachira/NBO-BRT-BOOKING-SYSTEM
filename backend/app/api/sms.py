"""Two-way SMS. Point your Africa's Talking incoming-message callback at POST /api/sms/incoming.
Riders can text:  TICKET BRT-ABC123   or   CANCEL BRT-ABC123"""
from fastapi import APIRouter, BackgroundTasks, Depends, Form
from fastapi.responses import PlainTextResponse
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Booking
from app.services import booking as svc
from app.services.notifications import send_sms, log_incoming, normalize, confirmation_text, cancellation_text

router = APIRouter(prefix="/api/sms", tags=["sms"])

@router.post("/incoming", response_class=PlainTextResponse)
def incoming(bg: BackgroundTasks, from_: str = Form(alias="from"), text: str = Form(), db: Session = Depends(get_db)):
    log_incoming(from_, text)
    parts = text.strip().upper().split()
    if len(parts) != 2 or parts[0] not in ("TICKET", "CANCEL"):
        reply = "BRT: text TICKET BRT-XXXXXX to see your ticket or CANCEL BRT-XXXXXX to cancel."
    else:
        b = db.get(Booking, parts[1])
        if not b or b.phone != normalize(from_):
            reply = "BRT: no booking found for this number and reference."
        elif parts[0] == "CANCEL":
            reply = cancellation_text(svc.to_ticket(svc.cancel_booking(db, b.ref, from_)))
        else:
            reply = confirmation_text(svc.to_ticket(b)).replace("confirmed", b.status)
    bg.add_task(send_sms, from_, reply)
    return "OK"
