"""Booking business logic: availability, pricing, seat allocation, cancellation."""
import datetime as dt, hashlib, hmac, random, string
from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from app import config
from app.models import Booking, BookedSeat
from app.schemas import BookingIn
from app.services import ml
from app.services.notifications import normalize
from app.services.transit import ROUTES, departures_for, minutes, sacco_mult, stops_for, fare_for, hhmm

EAT = dt.timezone(dt.timedelta(hours=3))
def now_eat(): return dt.datetime.now(EAT)
def check(route, direction):
    if route not in ROUTES or direction not in ("to_cbd", "from_cbd"):
        raise HTTPException(404, "Unknown route or direction")
def code(n): return "".join(random.choices(string.ascii_uppercase + string.digits, k=n))

def to_ticket(b: Booking):
    st = dict(stops_for(b.route, b.direction))
    return dict(ref=b.ref, sacco=b.sacco, route=ROUTES[b.route]["name"], color=ROUTES[b.route]["color"],
                direction=b.direction, date=b.date.isoformat(), board=b.board, alight=b.alight,
                board_time=hhmm(b.dep + minutes(b.route, st[b.board])), arrive_time=hhmm(b.dep + minutes(b.route, st[b.alight])),
                pax=b.pax, seats=b.seats_txt.split(","), fare=b.fare, name=b.name, pay_ref=b.pay_ref, status=b.status)

def get_booking(db: Session, ref: str) -> Booking:
    b = db.get(Booking, ref.upper())
    if not b: raise HTTPException(404, "Ticket not found")
    return b

def create_booking(db: Session, p: BookingIn) -> Booking:
    check(p.route, p.direction)
    mult = sacco_mult(p.route, p.sacco)
    if mult is None: raise HTTPException(400, "Unknown SACCO for this route")
    st = dict(stops_for(p.route, p.direction)); names = list(st)
    if p.board not in st or p.alight not in st or names.index(p.board) >= names.index(p.alight):
        raise HTTPException(400, "Invalid stops")
    if p.dep not in departures_for(p.route): raise HTTPException(400, "No such departure")
    today = now_eat().date()
    if not today <= p.date <= today + dt.timedelta(days=30):
        raise HTTPException(400, "Book between today and 30 days ahead")
    load = float(ml.predict(p.route, p.direction, p.date, [p.dep + minutes(p.route, st[p.board])])[0])
    unit = fare_for(p.route, st[p.alight] - st[p.board], load, mult)
    taken = set(db.scalars(select(BookedSeat.seat).where(
        BookedSeat.route == p.route, BookedSeat.direction == p.direction,
        BookedSeat.date == p.date, BookedSeat.dep == p.dep, BookedSeat.sacco == p.sacco)))
    free = [s for s in range(1, config.RESERVABLE + 1) if s not in taken]
    if len(free) < p.pax: raise HTTPException(409, f"Only {len(free)} seats left on this bus")
    seats = free[:p.pax]
    b = Booking(ref="BRT-" + code(6), route=p.route, sacco=p.sacco, direction=p.direction, date=p.date, dep=p.dep,
                board=p.board, alight=p.alight, pax=p.pax, seats_txt=",".join(map(str, seats)),
                fare=unit * p.pax, name=p.name, phone=normalize(p.phone), pay_ref="MP" + code(8))  # mock M-Pesa receipt
    b.seats = [BookedSeat(route=p.route, sacco=p.sacco, direction=p.direction, date=p.date, dep=p.dep, seat=s) for s in seats]
    db.add(b)
    try: db.commit()
    except IntegrityError:   # another buyer took a seat at the same instant
        db.rollback(); raise HTTPException(409, "Those seats were just taken. Please try again.")
    return b

def cancel_booking(db: Session, ref: str, phone: str) -> Booking:
    b = get_booking(db, ref)
    if b.phone != normalize(phone): raise HTTPException(404, "No booking matches that reference and phone")
    if b.status == "confirmed":
        b.seats.clear(); b.status = "cancelled"; db.commit()   # frees seats for resale
    return b

def sign(ref: str) -> str:
    return hmac.new(config.SECRET_KEY.encode(), ref.encode(), hashlib.sha256).hexdigest()[:10]

def qr_payload(t) -> str:
    """Text inside the QR code: reference, signature, passenger, SACCO, date+hour, seats."""
    return f"BRT|{t['ref']}|{sign(t['ref'])}|{t['name']}|{t['sacco']}|{t['date']} {t['board_time']}|{','.join(t['seats'])}"
