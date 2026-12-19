import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from app import tools
from app.db import Base, Order
<<<<<<< HEAD
from app.agent import prevent_unsupported_actions, SUPPORTED_ACTIONS
=======
>>>>>>> 25e46239e8dbb02cbaa6e8d28813d066e1ebe764

@pytest.fixture
def db():
    e = create_engine("sqlite://")
    Base.metadata.create_all(e)
    with Session(e) as s:
        s.add(Order(id=1, customer_id="A", product="Jacket", size="L", status="delivered")); s.commit()
        yield s

def test_isolation(db):
    assert tools.get_orders(db, "B") == []
    with pytest.raises(ValueError):
        tools.request_exchange(db, "B", 1, "XL")

def test_out_of_stock(db):
    assert tools.request_exchange(db, "A", 1, "XL")["eligible"] is False
<<<<<<< HEAD

def test_unsupported_action_claim_is_replaced():
    reply = "I have issued your refund and cancelled the order."
    assert prevent_unsupported_actions(reply) == SUPPORTED_ACTIONS

def test_supported_exchange_language_is_preserved():
    reply = "I prepared the exchange. Confirm it to submit the request."
    assert prevent_unsupported_actions(reply) == reply

def test_unsupported_shipment_offer_is_replaced():
    reply = "I can arrange a new prioritized shipment for you right away."
    assert prevent_unsupported_actions(reply) == SUPPORTED_ACTIONS
=======
>>>>>>> 25e46239e8dbb02cbaa6e8d28813d066e1ebe764
