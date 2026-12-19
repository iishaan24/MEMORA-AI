<<<<<<< HEAD
# MEMORA AI — StyleSphere customer support

React/Vite frontend, FastAPI backend, SQLite local database, optional Groq and Hindsight Cloud integrations. This revision adds demo-level frontend, backend and security improvements while preserving the original walkthrough's green theme, seeded customer history, demo dashboard and complaint classification. The walkthrough was a reconstructed preview rather than a recording of every live screen.

## Windows PowerShell setup

Extract the ZIP. Open PowerShell inside the extracted project folder.

### Backend
```powershell
cd backend
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
notepad .env
```
Set JWT_SECRET to a private random string of at least 32 characters. Generate one with:
```powershell
.\.venv\Scripts\python.exe -c "import secrets; print(secrets.token_urlsafe(48))"
```
Set SEED_PASSWORD to your chosen demo login password (8–72 bytes). Add the real Groq and Hindsight keys if available; leave blank for the local demo. Save .env.
```powershell
.\.venv\Scripts\python.exe seed.py
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --port 8000
```
API: http://localhost:8000/docs

### Frontend (new PowerShell window at project root)
```powershell
cd frontend
npm ci
npm run dev
```
Open http://localhost:5173. Vite proxies /api to the local backend; the browser uses an HttpOnly, SameSite=Strict session cookie instead of storing JWTs in localStorage. If Windows blocks installed executables, consult your device administrator; this project does not bypass enforced security controls.

## Demo accounts
Both use the SEED_PASSWORD chosen above.
- Admin: admin@example.com
- Rahul Sharma: rahul@example.com

Initial data: six customers, 20 tickets (4 open, 10 resolved, 6 pending), ten local memory records. In Rahul's chat, send: "My replacement is still delayed, and I am frustrated." The local fallback classifies this Frustrated / Complaint / Elevated. Admin → Analytics displays the record. Offline mode explicitly reports unavailable Groq/Hindsight and does not invent support actions. Local records appear in Memory Explorer, labeled as local demo history.

## Cloud
For a fresh cloud demo, configure HINDSIGHT_BASE_URL, HINDSIGHT_API_KEY and GROQ_API_KEY in backend/.env, then from backend run:
```powershell
.\.venv\Scripts\python.exe seed.py --cloud
.\.venv\Scripts\python.exe ..\scripts\live_checks.py
```
Cloud seeding uploads fictional demo history; rerunning may duplicate cloud memories. Live smoke test creates and removes a temporary fictional bank; API usage may incur charges. No cloud credentials are bundled. A successful local test is not evidence of live cloud success.

## Tests
From backend:
```powershell
.\.venv\Scripts\python.exe -m pytest -q
$env:PYTHONPATH = (Get-Location).Path
.\.venv\Scripts\python.exe ..\scripts\api_checks.py
.\.venv\Scripts\python.exe ..\scripts\basic_checks.py
```
From frontend: npm run build; npm run lint.
Browser checks: install playwright into the backend venv, install Chromium with python -m playwright install chromium; build frontend, stop any servers on 8000 and 4173, and run scripts/browser_checks.py with that Python. Tests use temporary local databases and blank cloud settings. CHROMIUM_PATH optionally points to an installed browser.

## Existing databases
The included archive contains no database or secrets. This version adds columns and tables; use a new database for the demo. Back up any old database before changing DATABASE_URL. No migration for previous schemas is included. Docker/PostgreSQL configuration is supplied but not tested here.

## Database backup
For the local SQLite database, create a timestamped copy in `backups/`:
```powershell
py -3.13 scripts\backup_database.py
```
The script supports SQLite only. For PostgreSQL, use `pg_dump` and store the result securely.

## Demo security and reliability settings
- Cookie sessions expire after one hour. Local HTTP uses COOKIE_SECURE=false; set COOKIE_SECURE=true when served over HTTPS. Use a same-origin reverse proxy for deployment or configure trusted frontend origin in CORS_ORIGINS. Browser cookie mode does not return JWTs to JavaScript; non-browser bearer-token clients remain supported.
- Browser mutation requests require an explicitly trusted Origin. No-store responses for API endpoints.
- In a single-process demo, general API traffic is capped at 180 requests/minute per observed IP; five failed login attempts for an IP/email pair or 15 per IP within five minutes temporarily block more attempts. These limits are held in RAM and reset on restart.
- Chat request keys prevent duplicate successful request replays in the local database. Matching active tickets and exchange requests reuse the original. This is single-process demo protection, not exactly-once processing across crashes or distributed workers.
- A basic prompt filter, untrusted-history separation, scoped tools and input checks reduce common prompt injection risks; not a guarantee of LLM security. Live providers still need real credential verification.
- Dashboard refreshes every 15 seconds while visible and on window focus; failure retains prior data. UI provides loading and outcome notifications.
=======
# MEMORA AI
A customer support agent for the fictional StyleSphere store. "Your customer never has to repeat their story."

## Tech stack
| Part | Choice |
|---|---|
| API | Python 3.11+, FastAPI, Uvicorn |
| Database | PostgreSQL, SQLAlchemy (source of truth for orders and tickets) |
| Memory | Hindsight Cloud, `hindsight-client` |
| LLM | Groq, `openai/gpt-oss-120b` (change with `GROQ_MODEL`; `openai/gpt-oss-20b` is a smaller option) |
| Auth | bcrypt, JWT |

## Install (Windows PowerShell)
Install Python 3.11+ and PostgreSQL. Get API keys from https://console.groq.com and https://ui.hindsight.vectorize.io. Then, from the project folder:

```powershell
psql -U postgres -c "CREATE DATABASE memora;"
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
notepad .env
python seed.py
uvicorn app.main:app --reload
```
API docs: http://localhost:8000/docs

## Environment variables
| Name | Purpose |
|---|---|
| DATABASE_URL | PostgreSQL connection (use your own password) |
| JWT_SECRET | Signs login tokens |
| GROQ_API_KEY, GROQ_MODEL | LLM access and model |
| HINDSIGHT_API_KEY, HINDSIGHT_BASE_URL | Memory service |
| SEED_PASSWORD | Password for the demo accounts |

## How the agent works
1. Recalls memories from the customer's own bank (`ss_customer_<id>`).
2. Sends them with recent messages to the LLM.
3. Runs tools: orders, tickets, escalation, exchange check.
4. Classifies sentiment and saves both messages.
5. Retains the exchange and verified tool results in Hindsight.

Exchanges stay pending until the customer calls the confirm endpoint.

## Run the demo
1. In `/docs`, call `POST /api/auth/login` with `rahul@example.com` and your SEED_PASSWORD. Click **Authorize** and paste the token.
2. Send these to `POST /api/chat`, one at a time:
   - "My black denim jacket arrived with a damaged button."
   - "Any update on my replacement?"
   - "It's too small. Can I exchange it for XL?"
   - "Do you remember what happened with my earlier order?"
3. Confirm with `POST /api/actions/{action_id}/confirm`.
4. View memory at `GET /api/customers/CUST-1024/memory`.

Hindsight may take a moment to make new memories searchable.

## Tests
```powershell
python -m pytest
```
These cover customer isolation and stock checks. They don't call Groq or Hindsight.

## Layout
`backend/app`: `main.py` (API), `agent.py`, `memory.py`, `tools.py`, `db.py`. Also `seed.py` and `tests/`.

## Not built yet
React frontend and dashboard, WebSockets, registration, returns and refunds, product management, analytics, memory correction and deletion, audit logs, Alembic migrations, the full synthetic dataset, evaluation module.
>>>>>>> 25e46239e8dbb02cbaa6e8d28813d066e1ebe764
