import datetime as dt
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select, func
from sqlalchemy.orm import Session
from app import config
from app.database import get_db
from app.models import BookedSeat
from app.services import ml
from app.services.booking import check, now_eat
from app.services.transit import ROUTES, SACCOS, departures_for, minutes, sacco_mult, stops_for, fare_for, hhmm, level

router = APIRouter(prefix="/api", tags=["catalog"])

def _saccos(k):
    return [dict(name=n, tier=t if m == 1 else f"{t} · +{round((m - 1) * 100)}% fare") for n, t, m in SACCOS[k]]

def _dur(route, ka, kb): return minutes(route, ka) - minutes(route, kb)

@router.get("/routes")
def routes():
    return [dict(id=k, name=v["name"], terminus=v["terminus"], color=v["color"], length_km=v["stops"][-1][1],
                 stops=[s[0] for s in v["stops"]], saccos=_saccos(k)) for k, v in ROUTES.items()]

@router.get("/departures")
def departures(route: str, direction: str, date: dt.date, board: str, alight: str, sacco: str, db: Session = Depends(get_db)):
    check(route, direction)
    mult = sacco_mult(route, sacco)
    if mult is None: raise HTTPException(400, "Unknown SACCO for this route")
    st = stops_for(route, direction); names = [s[0] for s in st]; pos = dict(st)
    if board not in pos or alight not in pos or names.index(board) >= names.index(alight):
        raise HTTPException(400, "Boarding stop must come before the alighting stop on this direction")
    kb, ka = pos[board], pos[alight]
    deps = departures_for(route)
    loads = ml.predict(route, direction, date, [t + minutes(route, kb) for t in deps])
    counts = dict(db.execute(select(BookedSeat.dep, func.count()).where(
        BookedSeat.route == route, BookedSeat.direction == direction, BookedSeat.date == date, BookedSeat.sacco == sacco
    ).group_by(BookedSeat.dep)).all())
    now = now_eat(); out = []
    for t, load in zip(deps, loads):
        at_board = t + minutes(route, kb)
        if date == now.date() and at_board <= now.hour * 60 + now.minute + 5: continue
        out.append(dict(dep=t, board_time=hhmm(at_board), arrive_time=hhmm(t + minutes(route, ka)),
                        minutes=_dur(route, ka, kb), load=round(float(load), 2), level=level(load),
                        seats_left=config.RESERVABLE - counts.get(t, 0), fare=fare_for(route, ka - kb, load, mult)))
    return dict(rain=bool(ml.rain_for(date)), departures=out)

@router.get("/forecast")
def forecast(route: str, direction: str, date: dt.date):
    check(route, direction)
    hours = list(range(5, 22))
    loads = ml.predict(route, direction, date, [h * 60 for h in hours])
    return [dict(hour=h, load=round(float(l), 2), level=level(l)) for h, l in zip(hours, loads)]
