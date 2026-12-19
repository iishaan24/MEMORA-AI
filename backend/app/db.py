import os
from datetime import datetime, timezone
from dotenv import load_dotenv
from sqlalchemy import ForeignKey, create_engine
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, sessionmaker

load_dotenv()
engine = create_engine(os.getenv("DATABASE_URL", "sqlite:///memora.db"))
Session = sessionmaker(engine, expire_on_commit=False)
now = lambda: datetime.now(timezone.utc)

class Base(DeclarativeBase): pass

class Customer(Base):
    __tablename__ = "customers"
    id: Mapped[str] = mapped_column(primary_key=True)
    name: Mapped[str]
    email: Mapped[str] = mapped_column(unique=True)
    password_hash: Mapped[str]
    role: Mapped[str] = mapped_column(default="customer")
    bank_id: Mapped[str] = mapped_column(unique=True)

class Owned:
    id: Mapped[int] = mapped_column(primary_key=True)
    customer_id: Mapped[str] = mapped_column(ForeignKey("customers.id"), index=True)
    created: Mapped[datetime] = mapped_column(default=now)

class Order(Owned, Base):
    __tablename__ = "orders"
    product: Mapped[str]
    size: Mapped[str]
    status: Mapped[str]
<<<<<<< HEAD
    color: Mapped[str] = mapped_column(default="Black")
    total: Mapped[float] = mapped_column(default=0.0)
    payment: Mapped[str] = mapped_column(default="Paid")
=======
>>>>>>> 25e46239e8dbb02cbaa6e8d28813d066e1ebe764

class Stock(Base):
    __tablename__ = "stock"
    id: Mapped[int] = mapped_column(primary_key=True)
    product: Mapped[str]
    size: Mapped[str]
    quantity: Mapped[int]

class Ticket(Owned, Base):
    __tablename__ = "tickets"
    order_id: Mapped[int | None] = mapped_column(ForeignKey("orders.id"))
    issue: Mapped[str]
<<<<<<< HEAD
    category: Mapped[str] = mapped_column(default="General")
    priority: Mapped[str] = mapped_column(default="Normal")
=======
>>>>>>> 25e46239e8dbb02cbaa6e8d28813d066e1ebe764
    status: Mapped[str] = mapped_column(default="Open")

class Action(Owned, Base):  # sensitive actions wait here for confirmation
    __tablename__ = "actions"
    order_id: Mapped[int] = mapped_column(ForeignKey("orders.id"))
    new_size: Mapped[str]
    status: Mapped[str] = mapped_column(default="awaiting_confirmation")

class Message(Owned, Base):
    __tablename__ = "messages"
    role: Mapped[str]
    text: Mapped[str]
    sentiment: Mapped[str | None]
<<<<<<< HEAD
    intent: Mapped[str | None]
    urgency: Mapped[str | None]

class Product(Base):
    __tablename__ = "products"
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str]
    category: Mapped[str]
    price: Mapped[float]
    image_url: Mapped[str] = mapped_column(default="")

class MemoryRecord(Owned, Base):
    __tablename__ = "memory_records"
    category: Mapped[str]
    text: Mapped[str]

class ChatRequest(Base):
    __tablename__ = "chat_requests"
    customer_id: Mapped[str] = mapped_column(ForeignKey("customers.id"), primary_key=True)
    key: Mapped[str] = mapped_column(primary_key=True)
    message: Mapped[str]
    response_json: Mapped[str]
=======
>>>>>>> 25e46239e8dbb02cbaa6e8d28813d066e1ebe764
