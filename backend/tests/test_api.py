import datetime as dt
from fastapi.testclient import TestClient
from app.main import app

DAY = (dt.date.today() + dt.timedelta(days=1)).isoformat()
BODY = dict(route="thika", sacco="Super Metro", direction="to_cbd", date=DAY, dep=450, board="Thika",
            alight="Nairobi CBD", pax=2, name="Test User", phone="0712345678")

def test_full_flow():
    with TestClient(app) as c:
        assert len(c.get("/api/routes").json()) == 6
        deps = c.get(f"/api/departures?route=thika&direction=to_cbd&date={DAY}&sacco=Super Metro&board=Thika&alight=Nairobi CBD").json()
        assert deps["departures"][0]["seats_left"] == 60
        r = c.post("/api/bookings", json=BODY); assert r.status_code == 201
        t = r.json(); assert t["seats"] == ["1", "2"]
        assert c.post("/api/bookings", json={**BODY, "name": "Second"}).json()["seats"] == ["3", "4"]
        assert len(c.get(f"/api/bookings/{t['ref']}/messages").json()) == 1
        assert c.post(f"/api/bookings/{t['ref']}/cancel", json={"phone": "0700000000"}).status_code == 404
        assert c.post(f"/api/bookings/{t['ref']}/cancel", json={"phone": "0712345678"}).json()["status"] == "cancelled"

def test_bad_stops_rejected():
    with TestClient(app) as c:
        assert c.post("/api/bookings", json={**BODY, "board": "Nairobi CBD", "alight": "Thika"}).status_code == 400

def test_long_distance_route():
    with TestClient(app) as c:
        q = f"route=mombasa&direction=from_cbd&date={DAY}&sacco=Mash Express&board=Nairobi CBD&alight=Mombasa"
        d = c.get(f"/api/departures?{q}").json()["departures"]
        assert d and d[0]["minutes"] == 485 and d[0]["fare"] > 1000
        b = c.post("/api/bookings", json={**BODY, "route": "mombasa", "sacco": "Mash Express", "direction": "from_cbd", "dep": d[0]["dep"],
                   "board": "Nairobi CBD", "alight": "Mombasa", "pax": 1})
        assert b.status_code == 201, b.text

def test_sacco_ticket_qr_and_verify():
    with TestClient(app) as c:
        assert c.post("/api/bookings", json={**BODY, "sacco": "Nope"}).status_code == 400
        t = c.post("/api/bookings", json={**BODY, "sacco": "Forward Travelers", "pax": 1}).json()
        assert t["sacco"] == "Forward Travelers" and t["name"] == "Test User" and t["board_time"]
        q = c.get(f"/api/bookings/{t['ref']}/qr.svg")
        assert q.status_code == 200 and q.headers["content-type"].startswith("image/svg")
        from app.services.booking import qr_payload
        v = c.get("/api/verify", params={"code": qr_payload(t)}).json()
        assert v["valid"] and v["sacco"] == "Forward Travelers"
        assert c.get("/api/verify", params={"code": f"BRT|{t['ref']}|forged0000|x"}).status_code == 400
