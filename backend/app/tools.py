"""Business tools. customer_id always comes from the login token, never from the LLM."""
from sqlalchemy import select
from .db import Action, Order, Stock, Ticket

def _row(o):
    return {c.name: str(getattr(o, c.name)) for c in o.__table__.columns}

def _own(db, cid, order_id):
    order = db.get(Order, order_id)
    if not order or order.customer_id != cid:
        raise ValueError("Order not found")
    return order

def get_orders(db, cid):
    return [_row(o) for o in db.scalars(select(Order).where(Order.customer_id == cid))]

def get_tickets(db, cid):
    return [_row(t) for t in db.scalars(select(Ticket).where(Ticket.customer_id == cid))]

def create_ticket(db, cid, issue, order_id=None):
<<<<<<< HEAD
    if not isinstance(issue, str) or not (1 <= len(issue.strip()) <= 500):
        raise ValueError("Invalid ticket issue")
    issue = " ".join(issue.split())
    if order_id is not None:
        if type(order_id) is not int or order_id < 1:
            raise ValueError("Invalid order ID")
        _own(db, cid, order_id)
    existing = db.scalars(select(Ticket).where(Ticket.customer_id == cid, Ticket.order_id == order_id, Ticket.status != "Resolved")).all()
    for ticket in existing:
        if " ".join(ticket.issue.split()).casefold() == issue.casefold():
            return _row(ticket)
=======
    if order_id is not None:
        _own(db, cid, order_id)
>>>>>>> 25e46239e8dbb02cbaa6e8d28813d066e1ebe764
    t = Ticket(customer_id=cid, issue=issue, order_id=order_id)
    db.add(t); db.commit()
    return _row(t)

def escalate(db, cid, ticket_id):
<<<<<<< HEAD
    if type(ticket_id) is not int or ticket_id < 1:
        raise ValueError("Invalid ticket ID")
=======
>>>>>>> 25e46239e8dbb02cbaa6e8d28813d066e1ebe764
    t = db.get(Ticket, ticket_id)
    if not t or t.customer_id != cid:
        raise ValueError("Ticket not found")
    t.status = "Escalated"; db.commit()
    return _row(t)

def request_exchange(db, cid, order_id, new_size):
<<<<<<< HEAD
    if type(order_id) is not int or not isinstance(new_size, str) or not 1 <= len(new_size.strip()) <= 20:
        raise ValueError("Invalid exchange parameters")
    new_size = new_size.strip().upper()
=======
>>>>>>> 25e46239e8dbb02cbaa6e8d28813d066e1ebe764
    order = _own(db, cid, order_id)
    if order.status != "delivered":
        return {"eligible": False, "reason": f"Order is {order.status}, not delivered"}
    stock = db.scalar(select(Stock).where(Stock.product == order.product, Stock.size == new_size))
    if not stock or stock.quantity < 1:
        return {"eligible": False, "reason": "Size out of stock"}
<<<<<<< HEAD
    a = db.scalar(select(Action).where(Action.customer_id == cid, Action.order_id == order_id, Action.new_size == new_size, Action.status.in_(["awaiting_confirmation", "exchange_requested"])))
    if a:
        return {"eligible": True, "action_id": a.id, "status": a.status}
=======
>>>>>>> 25e46239e8dbb02cbaa6e8d28813d066e1ebe764
    a = Action(customer_id=cid, order_id=order_id, new_size=new_size)
    db.add(a); db.commit()
    return {"eligible": True, "action_id": a.id, "status": a.status}

TOOLS = {f.__name__: f for f in (get_orders, get_tickets, create_ticket, escalate, request_exchange)}

def _spec(name, desc, **props):
    required = [k for k in props if not (name == "create_ticket" and k == "order_id")]
    return {"type": "function", "function": {"name": name, "description": desc, "parameters": {
        "type": "object", "properties": {k: {"type": v} for k, v in props.items()}, "required": required}}}

SPECS = [
    _spec("get_orders", "List the customer's orders with live status"),
    _spec("get_tickets", "List the customer's tickets"),
    _spec("create_ticket", "Open a support ticket", issue="string", order_id="integer"),
    _spec("escalate", "Escalate a ticket to a human", ticket_id="integer"),
    _spec("request_exchange", "Check stock and prepare an exchange that the customer must confirm",
          order_id="integer", new_size="string"),
]
