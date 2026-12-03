import hmac, io
import segno
from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Response
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import MessageLog
from app.schemas import BookingIn, CancelIn
from app.services import booking as svc
from app.services.notifications import send_sms, confirmation_text, cancellation_text

router = APIRouter(prefix="/api/bookings", tags=["bookings"])

@router.post("", status_code=201)
def book(p: BookingIn, bg: BackgroundTasks, db: Session = Depends(get_db)):
    b = svc.create_booking(db, p); t = svc.to_ticket(b)
    bg.add_task(send_sms, b.phone, confirmation_text(t), b.ref)      # SMS goes out after the response
    return t

@router.get("/{ref}")
def get_ticket(ref: str, db: Session = Depends(get_db)):
    return svc.to_ticket(svc.get_booking(db, ref))

@router.post("/{ref}/cancel")
def cancel(ref: str, body: CancelIn, bg: BackgroundTasks, db: Session = Depends(get_db)):
    b = svc.cancel_booking(db, ref, body.phone); t = svc.to_ticket(b)
    bg.add_task(send_sms, b.phone, cancellation_text(t), b.ref)
    return t

@router.get("/{ref}/messages")
def messages(ref: str, db: Session = Depends(get_db)):
    rows = db.scalars(select(MessageLog).where(MessageLog.ref == ref.upper()).order_by(MessageLog.id)).all()
    return [dict(to=m.phone, body=m.body, status=m.status, at=m.created.isoformat()) for m in rows]

@router.get("/{ref}/qr.svg")
def qr(ref: str, db: Session = Depends(get_db)):
    """Signed QR code image for the ticket."""
    payload = svc.qr_payload(svc.to_ticket(svc.get_booking(db, ref)))
    buf = io.BytesIO()
    segno.make(payload, error="m").save(buf, kind="svg", scale=6, border=2, light="white", xmldecl=False)
    return Response(buf.getvalue(), media_type="image/svg+xml")

verify_router = APIRouter(prefix="/api", tags=["verify"])

@verify_router.get("/verify")
def verify(code: str, db: Session = Depends(get_db)):
    """Gate check: pass the text read from the QR code."""
    p = code.split("|")
    if len(p) < 3 or p[0] != "BRT" or not hmac.compare_digest(p[2], svc.sign(p[1])):
        raise HTTPException(400, "Invalid or forged ticket code")
    t = svc.to_ticket(svc.get_booking(db, p[1]))
    return dict(valid=t["status"] == "confirmed", status=t["status"], **{k: t[k] for k in
                ("ref", "name", "sacco", "route", "board", "alight", "date", "board_time", "seats")})
