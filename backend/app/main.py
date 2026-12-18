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

class Chat(BaseModel):
    message: str = Field(min_length=1, max_length=2000)

def db():
    with Session() as s:
        yield s

def current(cred: HTTPAuthorizationCredentials = Depends(HTTPBearer()), s=Depends(db)):
    try:
        uid = jwt.decode(cred.credentials, os.environ["JWT_SECRET"], algorithms=["HS256"])["sub"]
    except jwt.PyJWTError:
        raise HTTPException(401, "Invalid token")
    user = s.get(Customer, uid)
    if not user:
        raise HTTPException(401, "Unknown user")
    return user

@app.post("/api/auth/login")
def login(body: Login, s=Depends(db)):
    u = s.query(Customer).filter_by(email=body.email).first()
    if not u or not bcrypt.checkpw(body.password.encode(), u.password_hash.encode()):
        raise HTTPException(401, "Wrong email or password")
    return {"token": jwt.encode({"sub": u.id, "exp": int(time.time()) + 3600}, os.environ["JWT_SECRET"], algorithm="HS256")}

@app.post("/api/chat")
def chat(body: Chat, user=Depends(current), s=Depends(db)):
    return agent.chat(s, user, body.message)

@app.post("/api/actions/{action_id}/confirm")
def confirm(action_id: int, user=Depends(current), s=Depends(db)):
    a = s.get(Action, action_id)
    if not a or a.customer_id != user.id or a.status != "awaiting_confirmation":
        raise HTTPException(404, "No pending action")
    a.status = "exchange_requested"; s.commit()
    memory.retain(user.bank_id, f"Customer confirmed exchange request for order {a.order_id}, size {a.new_size}. Not yet completed.")
    return {"status": a.status}

@app.get("/api/tickets")
def tickets(user=Depends(current), s=Depends(db)):
    return tools.get_tickets(s, user.id)

@app.get("/api/customers/{cid}/memory")
def customer_memory(cid: str, user=Depends(current), s=Depends(db)):
    if user.id != cid and user.role != "admin":
        raise HTTPException(403, "Forbidden")
    target = s.get(Customer, cid)
    if not target:
        raise HTTPException(404, "Not found")
    return {"memories": memory.recall(target.bank_id, "preferences, complaints, resolutions, unresolved issues"),
            "summary": memory.reflect(target.bank_id, "Summarize history, unresolved issues and what solutions worked")}

class Register(Login):
    name: str = Field(min_length=1, max_length=80)
    password: str = Field(min_length=8, max_length=72)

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

@app.get("/api/auth/me")
def me(user=Depends(current)):
    return {"id": user.id, "name": user.name, "role": user.role}

def mine(s, model, user):
    return [tools._row(x) for x in s.query(model).filter_by(customer_id=user.id).order_by(model.id)]

@app.get("/api/messages")
def messages(user=Depends(current), s=Depends(db)):
    return mine(s, Message, user)

@app.get("/api/orders")
def orders(user=Depends(current), s=Depends(db)):
    return mine(s, Order, user)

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
