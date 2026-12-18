import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from app import tools
from app.db import Base, Order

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
