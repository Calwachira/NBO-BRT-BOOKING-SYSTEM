# API reference
Base URL `http://127.0.0.1:8000`. Live, testable docs: `/docs`. Dates are `YYYY-MM-DD`.
`direction` is `to_cbd` or `from_cbd`. Route ids: `thika`, `limuru`, `nakuru`, `langata`, `ngong`, `mombasa`.

| Method | Path | Description |
|---|---|---|
| GET | `/api/routes` | Corridors, terminus, length and stops |
| GET | `/api/departures?route&direction&date&board&alight&sacco` | Departures with predicted crowd level, seats left, fare |
| GET | `/api/forecast?route&direction&date` | Predicted load for each hour, 05:00-21:00 |
| POST | `/api/bookings` | Create a booking, returns the ticket (SMS sent) |
| GET | `/api/bookings/{ref}` | Fetch a ticket |
| POST | `/api/bookings/{ref}/cancel` | Cancel; body `{"phone": "..."}` must match the booking |
| GET | `/api/bookings/{ref}/messages` | SMS history for a booking |
| GET | `/api/bookings/{ref}/qr.svg` | Signed QR code image for the ticket |
| GET | `/api/verify?code=` | Gate check: pass the QR text; returns validity, passenger, SACCO, hour, seats |
| POST | `/api/sms/incoming` | Africa's Talking webhook (form fields `from`, `text`) |

## Create a booking
```bash
curl -X POST http://127.0.0.1:8000/api/bookings -H "Content-Type: application/json" -d '{
  "route":"thika","sacco":"Super Metro","direction":"to_cbd","date":"2026-12-01","dep":450,
  "board":"Thika","alight":"Nairobi CBD","pax":2,"name":"Jane Wanjiku","phone":"0712345678"}'
```
`dep` is minutes after midnight at the terminus (450 = 07:30); use values from `/api/departures`.

## Errors
| Code | Meaning |
|---|---|
| 400 | Invalid stops, departure or date (book today to 30 days ahead) |
| 404 | Unknown route, ticket, or phone mismatch on cancel |
| 409 | Not enough seats left |
| 422 | Field validation failed (e.g. phone must be `07..`, `01..` or `+254..`) |
