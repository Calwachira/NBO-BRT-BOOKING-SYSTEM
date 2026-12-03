# Configuration (.env)

Settings are read from `.env` in the project root (copy `.env.example`). Environment variables override it.

| Variable | Default | Meaning |
|---|---|---|
| `DATABASE_URL` | `sqlite:///./brt.db` | SQLite file, or `postgresql+psycopg2://user:pass@host:5432/dbname` |
| `SMS_PROVIDER` | `console` | `console` prints SMS in the terminal; `africastalking` sends real SMS |
| `AT_USERNAME` | `sandbox` | Africa's Talking username (`sandbox` for testing) |
| `AT_API_KEY` | empty | Africa's Talking API key |
| `AT_SENDER_ID` | empty | Approved sender name (production only) |

## PostgreSQL
1. `pip install -r backend/requirements/postgres.txt`
2. Create the database: `createdb brt`
3. Set `DATABASE_URL=postgresql+psycopg2://user:pass@localhost:5432/brt`
4. Start the app; tables are created on first run.

## Two-way SMS
Expose the server publicly (`ngrok http 8000`) and set the Africa's Talking incoming-message
callback to `https://<public-url>/api/sms/incoming`. Riders can text `TICKET BRT-XXXXXX` or `CANCEL BRT-XXXXXX`.

## Moving data between machines
SQLite: copy `data/brt.db` into the new machine's `data/` folder while the server is stopped.
PostgreSQL: `pg_dump brt > brt.sql` then `psql brt < brt.sql` on the new machine.
