# Nairobi BRT Booking

Book bus seats in advance on the major Nairobi corridors, to and from the CBD: Get an instant ticket and an SMS confirmation.


| Corridor | Stops from the CBD |
|---|---|
| Thika Superhighway (A2) | Pangani, Muthaiga, Ruaraka, Kasarani, Githurai 45, Kahawa Sukari / KU, Ruiru, Juja, Thika |
| Limuru Road | Parklands, Gigiri, Ruaka, Banana, Tigoni, Limuru |
| Waiyaki Way / Nairobi-Nakuru Hwy (A104) | Westlands, Kangemi, Uthiru, Kinoo, Kikuyu, Limuru, Rironi, Mai Mahiu, Naivasha, Nakuru |
| Lang'ata / Magadi Road (C58) | Nyayo, Wilson Airport, Lang'ata, Bomas, Karen, Ongata Rongai, Kiserian, Kajiado |
| Ngong Road (C60) | Kilimani, Adams Arcade, Dagoretti Corner, Karen, Bulbul, Ngong |
| Mombasa Road (A8 / A104) | Nyayo, South B / South C, Industrial Area, Imara Daima, Cabanas / JKIA, Syokimau, Mlolongo, Athi River, Kitengela, Mombasa |

Stops, distances, speeds and departure frequency are set per route in `backend/app/services/transit.py`.

**Stack:** FastAPI, SQLAlchemy (SQLite or PostgreSQL), scikit-learn crowd forecasting, Africa's Talking SMS, plain HTML/CSS/JS frontend.

## Quick start
```bash
scripts/start.sh      # one step: setup + start + open browser   (Windows: scripts\start.bat)
```
Open http://127.0.0.1:8000. API docs: http://127.0.0.1:8000/docs. Full guide: [docs/INSTALL.md](docs/INSTALL.md).

## Project structure
```
brt-nairobi/
├── README.md
├── .env.example            settings template (copy to .env)
├── backend/
│   ├── requirements.txt    default install
│   ├── requirements/       base.txt, postgres.txt, dev.txt
│   ├── pytest.ini
│   ├── app/
│   │   ├── main.py         app start-up, routers, serves the frontend
│   │   ├── config.py       settings and paths
│   │   ├── database.py     engine and sessions
│   │   ├── models.py       tables: bookings, booked_seats, message_log
│   │   ├── schemas.py      request validation
│   │   ├── api/            catalog.py, bookings.py, sms.py     (endpoints)
│   │   └── services/       transit.py, ml.py, booking.py, notifications.py   (logic)
│   └── tests/              automated API tests
├── frontend/
│   ├── index.html
│   ├── css/styles.css
│   └── js/app.js
├── scripts/                setup / run / test for macOS, Linux, Windows
├── deploy/                 Dockerfile, docker-compose.yml (with PostgreSQL)
├── data/                   SQLite database lives here (created on first run)
└── docs/                   INSTALL, CONFIGURATION, API, TROUBLESHOOTING
```

## Documentation
- [docs/INSTALL.md](docs/INSTALL.md): install on any machine (scripts, manual, Docker)
- [docs/CONFIGURATION.md](docs/CONFIGURATION.md): `.env`, PostgreSQL, real SMS, moving data
- [docs/API.md](docs/API.md): endpoints and examples
- [docs/TROUBLESHOOTING.md](docs/TROUBLESHOOTING.md): common problems

## How it works
1. Pick a corridor, direction, date and stops. The ML model forecasts how full each bus will be.
2. Choose a departure; fare reflects demand (+10% when very full, -5% off-peak).
3. Pay (M-Pesa is simulated). Seats are locked by a database constraint, so no double-booking.
4. Choose a SACCO (matatu operator) for the route; premium operators add a fare surcharge.
5. A ticket with the passenger name, boarding hour, SACCO and a signed QR code appears and an SMS is sent. Riders can also text `TICKET BRT-XXXXXX` or `CANCEL BRT-XXXXXX`.
