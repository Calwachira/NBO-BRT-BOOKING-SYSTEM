# Installing on another machine

## 1. Prerequisites
| Need | Version | Check |
|---|---|---|
| Python | 3.10 or newer | `python --version` (Windows) / `python3 --version` (macOS, Linux) |
| Internet | first install only | downloads packages and the web font |

Install Python from https://www.python.org/downloads/ (Windows: tick **Add Python to PATH**).
Docker and PostgreSQL are optional.

## 2. Get the project
Unzip `brt-nairobi.zip` anywhere (for example `Documents`).

## 3. Fastest way: one step
**Windows:** open the inner `brt-nairobi` folder (the one containing `backend`, `frontend` and `scripts`), click the address bar, type `powershell`, press Enter, then run:
```
.\scripts\start.bat
```
(or double-click `scripts\start.bat`). It creates the environment, installs packages, starts the server and opens your browser.
**macOS / Linux:** `bash scripts/start.sh`

Keep that window open while you use the app. Closing it stops the server.

## 3A. Step-by-step setup (scripts)
**macOS / Linux**
```bash
cd brt-nairobi
bash scripts/setup.sh     # one time: creates .venv, installs packages, creates .env
bash scripts/run.sh       # starts the server
```
**Windows** (Command Prompt)
```
cd brt-nairobi
scripts\setup.bat
scripts\run.bat
```

## 3B. Manual setup
```bash
cd brt-nairobi
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r backend/requirements.txt
cp .env.example .env               # Windows: copy .env.example .env
cd backend
uvicorn app.main:app --reload
```

## 3C. Docker (includes PostgreSQL)
```bash
docker compose -f deploy/docker-compose.yml up --build
```
Data persists in the `pgdata` volume. Remove it with `docker compose -f deploy/docker-compose.yml down -v`.

## 4. Open the app
- Website: http://127.0.0.1:8000
- API docs: http://127.0.0.1:8000/docs
- Phone on the same Wi-Fi: `http://<computer-ip>:8000`

## 5. Run the tests (optional)
`bash scripts/test.sh` (Windows: `scripts\test.bat`)

## Requirements files (`backend/requirements/`)
| File | Use |
|---|---|
| `base.txt` | Runtime packages (installed by `backend/requirements.txt`) |
| `postgres.txt` | Base plus the PostgreSQL driver |
| `dev.txt` | Base plus pytest |
