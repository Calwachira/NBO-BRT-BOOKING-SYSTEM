# Troubleshooting

| Problem | Fix |
|---|---|
| `python` not found | Install Python 3.10+; on Windows tick "Add to PATH", or use `py` instead of `python` |
| `Permission denied` on a script | Run it with bash, e.g. `bash scripts/setup.sh` |
| PowerShell blocks `activate` | `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`, or use Command Prompt |
| scikit-learn or numpy fails to install | Upgrade pip (`python -m pip install --upgrade pip`) and use Python 3.10-3.12 |
| `ModuleNotFoundError: app` | Run `uvicorn app.main:app` from the `backend` folder (or use `scripts/run.sh`) |
| `Address already in use` | Another program uses port 8000: `uvicorn app.main:app --port 8001` |
| Page loads but fonts look plain | Offline; the app works, only the web font is missing |
| No SMS arrives | With `SMS_PROVIDER=console` messages print in the terminal. For real SMS check key, username and phone format (+254...) in `message_log` via `/api/bookings/{ref}/messages` |
| Postgres `connection refused` | Make sure the server is running and `DATABASE_URL` host, port and credentials are right |
| First start takes a few seconds | The ML model trains at startup |
| Want a clean database | Stop the server and delete `data/brt.db` (SQLite) |

## Errors seen in practice
| Message | Cause and fix |
|---|---|
| `ERR_ADDRESS_INVALID` for `0.0.0.0:8000` | Browsers cannot open `0.0.0.0`. Use `http://127.0.0.1:8000` |
| `ERR_CONNECTION_REFUSED` for `127.0.0.1:8000` | The server is not running. Start it with `scripts\start.bat` and keep the window open |
| `Could not open requirements file: requirements.txt` | You are in the wrong folder or used another project's command. Use `pip install -r backend\requirements.txt` from the inner `brt-nairobi` folder |
| `No module named 'src'` | `src.api:app` belongs to the NairobiMove project. This project uses `app.main:app` from inside `backend` |
| `Unable to copy ... venvlauncher.exe` | `.venv` is in use. Run `deactivate`, close other terminals and the editor's package indexing, delete `.venv`, run again. Avoid OneDrive folders; move the project to `C:\Projects` |
| `scripts\setup.bat is not recognized` in PowerShell | Put `.\` in front: `.\scripts\setup.bat` |
