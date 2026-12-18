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
