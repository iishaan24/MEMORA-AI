import os
import bcrypt
from app import memory
from app.db import Base, Customer, Order, Session, Stock, engine

Base.metadata.create_all(engine)
pw = bcrypt.hashpw(os.environ["SEED_PASSWORD"].encode(), bcrypt.gensalt()).decode()
people = [("CUST-1024", "Rahul Sharma", "rahul@example.com", "customer"),
          ("CUST-1025", "Priya Nair", "priya@example.com", "customer"),
          ("ADMIN-1", "Admin", "admin@example.com", "admin")]
with Session() as s:
    if s.get(Customer, "CUST-1024"):
        raise SystemExit("Already seeded")
    for cid, name, email, role in people:
        bank = "ss_customer_" + cid.split("-")[1]
        memory.create_bank(bank)
        s.add(Customer(id=cid, name=name, email=email, password_hash=pw, role=role, bank_id=bank))
    s.flush()
    s.add_all([Order(customer_id="CUST-1024", product="Black Denim Jacket", size="L", status="delivered"),
               Order(customer_id="CUST-1025", product="Floral Dress", size="M", status="shipped"),
               Stock(product="Black Denim Jacket", size="XL", quantity=4)])
    memory.retain("ss_customer_1024", "Rahul prefers XL, men's casual wear and black.")
    s.commit()
print("Seeded")
