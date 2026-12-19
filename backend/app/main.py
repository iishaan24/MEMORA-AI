<<<<<<< HEAD
import os, time, logging, json, re
from datetime import datetime, timedelta, timezone
from collections import Counter
from uuid import uuid4
from sqlalchemy import func
import bcrypt, jwt
from fastapi import Depends, FastAPI, HTTPException, Request, Response, Header
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel, Field, field_validator
from sqlalchemy.exc import IntegrityError
from .security import api_limit, login_limit, user_lock
from . import agent, memory, tools
from .db import Action, Base, Customer, Message, Order, Session, Ticket, Product, Stock, MemoryRecord, ChatRequest, engine

Base.metadata.create_all(engine)
app = FastAPI(title="MEMORA AI")
logger = logging.getLogger("uvicorn.error")
ORIGINS = {o.strip() for o in os.getenv("CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173,http://localhost:4173,http://127.0.0.1:4173").split(",") if o.strip()}
COOKIE = "memora_session"
SECURE_COOKIE = os.getenv("COOKIE_SECURE", "false").lower() == "true"
bearer = HTTPBearer(auto_error=False)

def trusted_origin(request):
    if request.headers.get("origin") not in ORIGINS:
        raise HTTPException(403, "Untrusted request origin")

@app.middleware("http")
async def protection(request: Request, call_next):
    try:
        if request.url.path.startswith("/api/") and request.method != "OPTIONS":
            ip = request.client.host if request.client else "unknown"
            api_limit.check(ip, 180, 60, record=True)
            if request.method not in {"GET", "HEAD"}:
                if request.cookies.get(COOKIE) or request.headers.get("x-auth-mode") == "cookie":
                    trusted_origin(request)
        response = await call_next(request)
    except HTTPException as exc:
        response = JSONResponse({"detail": exc.detail}, status_code=exc.status_code, headers=exc.headers)
    except Exception as exc:
        logger.error("Unhandled API failure path=%s type=%s", request.url.path.split("?")[0], type(exc).__name__)
        response = JSONResponse({"detail": "Unexpected server error"}, status_code=500)
    if request.url.path.startswith("/api/"):
        response.headers["Cache-Control"] = "no-store"
        response.headers["X-Content-Type-Options"] = "nosniff"
    return response

app.add_middleware(CORSMiddleware, allow_origins=list(ORIGINS), allow_credentials=True, allow_methods=["GET","POST","OPTIONS"], allow_headers=["Authorization","Content-Type","X-Auth-Mode","Idempotency-Key"])

def secret():
    value = os.getenv("JWT_SECRET")
    if not value or len(value) < 32:
        raise HTTPException(503, "Configure JWT_SECRET (32 or more characters)")
    return value

def customer_row(u):
    return {"id": u.id, "external_id": u.id, "name": u.name, "email": u.email, "role": u.role, "hindsight_bank_id": u.bank_id, "active": True}

@app.get("/api/health")
def health():
    return {"status": "ok", "groq_configured": bool(os.getenv("GROQ_API_KEY")), "hindsight_configured": bool(os.getenv("HINDSIGHT_API_KEY") and os.getenv("HINDSIGHT_BASE_URL"))}


class Login(BaseModel):
    email: str = Field(min_length=3, max_length=254)
    password: str = Field(min_length=1, max_length=72)

    @field_validator("email")
    @classmethod
    def valid_email(cls, value):
        value = value.strip().lower()
        if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", value):
            raise ValueError("Invalid email address")
        return value

    @field_validator("password")
    @classmethod
    def valid_password_bytes(cls, value):
        if len(value.encode()) > 72:
            raise ValueError("Password too long")
        return value
=======
import os, time
from uuid import uuid4
from sqlalchemy import func
import bcrypt, jwt
from fastapi import Depends, FastAPI, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel, Field
from . import agent, memory, tools
from .db import Action, Base, Customer, Message, Order, Session, Ticket, engine

Base.metadata.create_all(engine)
app = FastAPI(title="MEMORA AI")

class Login(BaseModel):
    email: str
    password: str
>>>>>>> 25e46239e8dbb02cbaa6e8d28813d066e1ebe764

class Chat(BaseModel):
    message: str = Field(min_length=1, max_length=2000)

<<<<<<< HEAD
    @field_validator("message")
    @classmethod
    def nonblank(cls, value):
        value = value.strip()
        if not value or any(ord(c) < 32 and c not in "\n\t\r" for c in value):
            raise ValueError("Message must contain valid text")
        return value

=======
>>>>>>> 25e46239e8dbb02cbaa6e8d28813d066e1ebe764
def db():
    with Session() as s:
        yield s

<<<<<<< HEAD
def current(request: Request, cred: HTTPAuthorizationCredentials | None = Depends(bearer), s=Depends(db)):
    token = cred.credentials if cred else request.cookies.get(COOKIE)
    if not token:
        raise HTTPException(401, "Sign in required")
    try:
        uid = jwt.decode(token, secret(), algorithms=["HS256"], options={"require":["sub","exp"]})["sub"]
=======
def current(cred: HTTPAuthorizationCredentials = Depends(HTTPBearer()), s=Depends(db)):
    try:
        uid = jwt.decode(cred.credentials, os.environ["JWT_SECRET"], algorithms=["HS256"])["sub"]
>>>>>>> 25e46239e8dbb02cbaa6e8d28813d066e1ebe764
    except jwt.PyJWTError:
        raise HTTPException(401, "Invalid token")
    user = s.get(Customer, uid)
    if not user:
        raise HTTPException(401, "Unknown user")
    return user

<<<<<<< HEAD
def login_response(u, request, response):
    token = jwt.encode({"sub": u.id, "exp": int(time.time()) + 3600}, secret(), algorithm="HS256")
    if request.headers.get("x-auth-mode") == "cookie":
        response.set_cookie(COOKIE, token, max_age=3600, httponly=True, secure=SECURE_COOKIE, samesite="strict", path="/api")
        return {"customer": customer_row(u)}
    # Preserve programmatic API compatibility; browser exclusively uses cookies.
    return {"token": token, "access_token": token, "customer": customer_row(u)}

@app.post("/api/auth/login")
def login(body: Login, request: Request, response: Response, s=Depends(db)):
    ip = request.client.host if request.client else "unknown"
    account_key = (ip, body.email)
    ip_key = (ip, "all")
    login_limit.check(account_key, 5, 300)
    login_limit.check(ip_key, 15, 300)
    u = s.query(Customer).filter_by(email=body.email).first()
    if not u or not bcrypt.checkpw(body.password.encode(), u.password_hash.encode()):
        login_limit.fail(account_key, 300)
        login_limit.fail(ip_key, 300)
        logger.warning("Login rejected; temporary attempt limits applied")
        raise HTTPException(401, "Wrong email or password")
    login_limit.clear(account_key)
    return login_response(u, request, response)

@app.post("/api/auth/logout")
def logout(request: Request, response: Response):
    trusted_origin(request)
    response.delete_cookie(COOKIE, path="/api", secure=SECURE_COOKIE, httponly=True, samesite="strict")
    return {"status": "signed_out"}

@app.post("/api/chat")
def chat(body: Chat, user=Depends(current), s=Depends(db), idempotency_key: str | None = Header(default=None)):
    if idempotency_key is not None and not re.fullmatch(r"[A-Za-z0-9_-]{8,100}", idempotency_key):
        raise HTTPException(422, "Invalid idempotency key")
    with user_lock(user.id):
        if idempotency_key:
            saved = s.get(ChatRequest, (user.id, idempotency_key))
            if saved:
                if saved.message != body.message:
                    raise HTTPException(409, "Request key already used for another message")
                return json.loads(saved.response_json)
        result = agent.chat(s, user, body.message)
        if idempotency_key:
            s.add(ChatRequest(customer_id=user.id, key=idempotency_key, message=body.message, response_json=json.dumps(result)))
            s.commit()
        return result
=======
@app.post("/api/auth/login")
def login(body: Login, s=Depends(db)):
    u = s.query(Customer).filter_by(email=body.email).first()
    if not u or not bcrypt.checkpw(body.password.encode(), u.password_hash.encode()):
        raise HTTPException(401, "Wrong email or password")
    return {"token": jwt.encode({"sub": u.id, "exp": int(time.time()) + 3600}, os.environ["JWT_SECRET"], algorithm="HS256")}

@app.post("/api/chat")
def chat(body: Chat, user=Depends(current), s=Depends(db)):
    return agent.chat(s, user, body.message)
>>>>>>> 25e46239e8dbb02cbaa6e8d28813d066e1ebe764

@app.post("/api/actions/{action_id}/confirm")
def confirm(action_id: int, user=Depends(current), s=Depends(db)):
    a = s.get(Action, action_id)
    if not a or a.customer_id != user.id or a.status != "awaiting_confirmation":
        raise HTTPException(404, "No pending action")
<<<<<<< HEAD
    o = s.get(Order, a.order_id)
    stock = s.query(Stock).filter_by(product=o.product, size=a.new_size).first() if o else None
    if not o or o.customer_id != user.id or o.status != "delivered" or not stock or stock.quantity < 1:
        raise HTTPException(409, "Exchange no longer eligible")
    count = s.query(Action).filter_by(id=action_id, customer_id=user.id, status="awaiting_confirmation").update({"status": "exchange_requested"})
    if count != 1:
        s.rollback()
        raise HTTPException(404, "No pending action")
    s.commit()
    s.refresh(a)
    try:
        memory.retain(user.bank_id, f"Customer confirmed exchange request for order {a.order_id}, size {a.new_size}. Not yet completed.")
    except Exception as exc:
        logger.warning("Memory write failed type=%s", type(exc).__name__)
        return {"status": a.status, "memory_error": "Hindsight write unavailable"}
=======
    a.status = "exchange_requested"; s.commit()
    memory.retain(user.bank_id, f"Customer confirmed exchange request for order {a.order_id}, size {a.new_size}. Not yet completed.")
>>>>>>> 25e46239e8dbb02cbaa6e8d28813d066e1ebe764
    return {"status": a.status}

@app.get("/api/tickets")
def tickets(user=Depends(current), s=Depends(db)):
<<<<<<< HEAD
    return mine(s, Ticket, user, all_admin=True)
=======
    return tools.get_tickets(s, user.id)
>>>>>>> 25e46239e8dbb02cbaa6e8d28813d066e1ebe764

@app.get("/api/customers/{cid}/memory")
def customer_memory(cid: str, user=Depends(current), s=Depends(db)):
    if user.id != cid and user.role != "admin":
        raise HTTPException(403, "Forbidden")
    target = s.get(Customer, cid)
    if not target:
        raise HTTPException(404, "Not found")
<<<<<<< HEAD
    local = s.query(MemoryRecord).filter_by(customer_id=cid).all()
    result = {}
    try:
        result = {"memories": memory.recall(target.bank_id, "preferences, complaints, resolutions, unresolved issues"),
                  "summary": memory.reflect(target.bank_id, "Summarize history, unresolved issues and what solutions worked")}
    except Exception as exc:
        logger.warning("Memory retrieval failed type=%s", type(exc).__name__)
        result = {"memories": [], "summary": "", "memory_error": "Hindsight memory retrieval unavailable; local records shown."}
    if local:
        result["local_records"] = [{"id": r.id, "category": r.category, "content": r.text, "source": "Local demo history"} for r in local]
    return result
=======
    return {"memories": memory.recall(target.bank_id, "preferences, complaints, resolutions, unresolved issues"),
            "summary": memory.reflect(target.bank_id, "Summarize history, unresolved issues and what solutions worked")}
>>>>>>> 25e46239e8dbb02cbaa6e8d28813d066e1ebe764

class Register(Login):
    name: str = Field(min_length=1, max_length=80)
    password: str = Field(min_length=8, max_length=72)

<<<<<<< HEAD
    @field_validator("name")
    @classmethod
    def name_nonblank(cls, value):
        value = value.strip()
        if not value or any(ord(c) < 32 for c in value):
            raise ValueError("Enter a valid name")
        return value

@app.post("/api/auth/register", status_code=201)
def register(body: Register, request: Request, response: Response, s=Depends(db)):
    if s.query(Customer).filter_by(email=body.email.strip().lower()).first():
        raise HTTPException(409, "Email already registered")
    cid = "CUST-" + uuid4().hex[:8].upper()
    bank = "ss_customer_" + cid[5:]
    if len(body.password.encode()) > 72 or "@" not in body.email:
        raise HTTPException(422, "Invalid email or password length")
    secret()
    try:
        memory.create_bank(bank)
    except Exception as exc:
        logger.warning("Memory bank provisioning failed type=%s", type(exc).__name__)
    s.add(Customer(id=cid, name=body.name, email=body.email.strip().lower(), role="customer", bank_id=bank,
                   password_hash=bcrypt.hashpw(body.password.encode(), bcrypt.gensalt()).decode()))
    try:
        s.commit()
    except IntegrityError:
        s.rollback()
        raise HTTPException(409, "Email already registered")
    return login_response(s.get(Customer, cid), request, response)
=======
@app.post("/api/auth/register", status_code=201)
def register(body: Register, s=Depends(db)):
    if s.query(Customer).filter_by(email=body.email).first():
        raise HTTPException(409, "Email already registered")
    cid = "CUST-" + uuid4().hex[:8].upper()
    bank = "ss_customer_" + cid[5:]
    memory.create_bank(bank)
    s.add(Customer(id=cid, name=body.name, email=body.email, role="customer", bank_id=bank,
                   password_hash=bcrypt.hashpw(body.password.encode(), bcrypt.gensalt()).decode()))
    s.commit()
    return login(Login(email=body.email, password=body.password), s)
>>>>>>> 25e46239e8dbb02cbaa6e8d28813d066e1ebe764

@app.get("/api/auth/me")
def me(user=Depends(current)):
    return {"id": user.id, "name": user.name, "role": user.role}

<<<<<<< HEAD
def mine(s, model, user, all_admin=False):
    q = s.query(model)
    if not (all_admin and user.role == "admin"):
        q = q.filter_by(customer_id=user.id)
    return [serialize(x) for x in q.order_by(model.id)]

def serialize(x):
    r = tools._row(x)
    if isinstance(x, Order):
        r.update(external_id=f"ORD-{x.id}", selected_size=x.size, selected_color=x.color, payment_status=x.payment, shipping_status=x.status.title(), order_total=x.total)
    if isinstance(x, Ticket):
        r.update(external_id=f"TKT-{x.id}", subject=x.issue, issue_category=x.category, priority=x.priority, updated_at=x.created.isoformat())
    return r
=======
def mine(s, model, user):
    return [tools._row(x) for x in s.query(model).filter_by(customer_id=user.id).order_by(model.id)]
>>>>>>> 25e46239e8dbb02cbaa6e8d28813d066e1ebe764

@app.get("/api/messages")
def messages(user=Depends(current), s=Depends(db)):
    return mine(s, Message, user)

@app.get("/api/orders")
def orders(user=Depends(current), s=Depends(db)):
<<<<<<< HEAD
    return mine(s, Order, user, all_admin=True)
=======
    return mine(s, Order, user)
>>>>>>> 25e46239e8dbb02cbaa6e8d28813d066e1ebe764

@app.get("/api/actions")
def actions(user=Depends(current), s=Depends(db)):
    return mine(s, Action, user)

def admin(user=Depends(current)):
    if user.role != "admin":
        raise HTTPException(403, "Admins only")
    return user

@app.get("/api/admin/overview")
def overview(_=Depends(admin), s=Depends(db)):
    moods = s.query(Message.sentiment, func.count()).filter(Message.sentiment.isnot(None)).group_by(Message.sentiment)
    return {"customers": [{"id": c.id, "name": c.name} for c in s.query(Customer).filter_by(role="customer")],
            "tickets": [tools._row(t) for t in s.query(Ticket)],
            "sentiment": [{"name": m, "count": n} for m, n in moods]}
<<<<<<< HEAD


@app.get("/api/customers")
def customers(_=Depends(admin), s=Depends(db)):
    return [customer_row(u) for u in s.query(Customer).filter_by(role="customer").order_by(Customer.id)]

@app.get("/api/customers/{cid}/timeline")
def timeline(cid: str, user=Depends(current), s=Depends(db)):
    if user.role != "admin" and user.id != cid:
        raise HTTPException(403, "Forbidden")
    if not s.get(Customer, cid):
        raise HTTPException(404, "Not found")
    events = [{"date": r.created.isoformat(), "source": r.category, "text": r.text} for r in s.query(MemoryRecord).filter_by(customer_id=cid)]
    events += [{"date": r.created.isoformat(), "source": "Conversation", "text": r.text} for r in s.query(Message).filter_by(customer_id=cid, role="user")]
    return sorted(events, key=lambda r: r["date"])

@app.get("/api/products")
def products(user=Depends(current), s=Depends(db)):
    return [{"id": p.id, "name": p.name, "category": p.category, "price": p.price, "image_url": p.image_url,
             "inventory_quantity": s.query(func.coalesce(func.sum(Stock.quantity),0)).filter(Stock.product == p.name).scalar()} for p in s.query(Product).order_by(Product.id)]

@app.get("/api/admin/analytics")
def analytics(_=Depends(admin), s=Depends(db)):
    tickets = s.query(Ticket).all()
    days = [(datetime.now(timezone.utc)-timedelta(days=i)).date().isoformat() for i in reversed(range(7))]
    counts = Counter(t.created.date().isoformat() for t in tickets)
    moods = Counter(m.sentiment for m in s.query(Message).filter(Message.sentiment.isnot(None)))
    return {"total_customers": s.query(Customer).filter_by(role="customer").count(),
            "open_tickets": sum(t.status == "Open" for t in tickets), "resolved_tickets": sum(t.status == "Resolved" for t in tickets),
            "memory_records": s.query(MemoryRecord).count(), "sentiment": dict(moods),
            "ticket_volume": [{"date": d, "count": counts[d]} for d in days]}

@app.get("/api/admin/sentiment")
def sentiment_records(_=Depends(admin), s=Depends(db)):
    return [{"sentiment": m.sentiment, "intent": m.intent or "General inquiry", "urgency": m.urgency or "standard"} for m in s.query(Message).filter(Message.sentiment.isnot(None)).order_by(Message.id.desc())]

@app.get("/api/search")
def search(q: str = "", user=Depends(current), s=Depends(db)):
    if len(q) > 100:
        raise HTTPException(422, "Search query is too long")
    query = q.strip().lower()
    if not query: return []
    rows = []
    if user.role == "admin":
        rows += [{"id": u.id, "page": "customers", "label": u.name, "detail": u.id} for u in s.query(Customer).filter_by(role="customer")]
    for model, page, prefix, field in [(Order,"orders","ORD","product"),(Ticket,"tickets","TKT","issue")]:
        records = s.query(model)
        if user.role != "admin": records = records.filter_by(customer_id=user.id)
        rows += [{"id": x.id, "page": page, "label": f"{prefix}-{x.id}", "detail": getattr(x,field)} for x in records]
    return [r for r in rows if query in (r["label"]+" "+r["detail"]).lower()][:25]
=======
>>>>>>> 25e46239e8dbb02cbaa6e8d28813d066e1ebe764
