<<<<<<< HEAD
"""Idempotent local demo seed. Cloud upload is explicit (--cloud)."""
import os, sys
from datetime import timedelta
import bcrypt
from app import memory
from app.db import Base, Customer, Order, Session, Stock, Product, Ticket, MemoryRecord, engine, now

def seed(cloud=False):
    Base.metadata.create_all(engine)
    pw = os.getenv("SEED_PASSWORD")
    if not pw or not 8 <= len(pw.encode()) <= 72:
        raise SystemExit("Set SEED_PASSWORD (8–72 bytes) in backend/.env")
    hashed = bcrypt.hashpw(pw.encode(), bcrypt.gensalt()).decode()
    people = [("CUST-1024","Rahul Sharma","rahul@example.com"),("CUST-1025","Priya Verma","priya@example.com"),
              ("CUST-1026","Arjun Mehta","arjun@example.com"),("CUST-1027","Sofia Patel","sofia@example.com"),
              ("CUST-1028","Daniel Kim","daniel@example.com"),("CUST-1029","Ananya Rao","ananya@example.com")]
    records = [
        ("Purchase","Rahul purchased a black denim jacket."),
        ("Complaint","Rahul reported a damaged button and requested a replacement."),
        ("Resolution","A replacement was approved for the damaged jacket."),
        ("Delivery","Rahul reported that the replacement delivery was delayed."),
        ("Preference","Rahul prefers XL and regular delivery updates."),
        ("Preference","Rahul Sharma prefers size XL and the color Black."),
    ]
    catalog = [("Black Denim Jacket","Outerwear",69.99),("Floral Dress","Dresses",49.99),("Classic T-shirt","Tops",19.99),("Slim Fit Jeans","Bottoms",39.99),("Cotton Hoodie","Outerwear",44.99)]
    with Session() as s:
        if not s.get(Customer,"CUST-1024"):
            for cid,name,email in people+[("ADMIN-1","MEMORA Admin","admin@example.com")]:
                s.add(Customer(id=cid,name=name,email=email,password_hash=hashed,role="admin" if cid.startswith("ADMIN") else "customer",bank_id="ss_customer_"+cid.split("-")[1] if cid.startswith("CUST") else "ss_admin"))
            s.flush()
            for name,cat,price in catalog:
                s.add(Product(name=name,category=cat,price=price))
                for size in ("S","M","L","XL"): s.add(Stock(product=name,size=size,quantity=4))
            for i,(cid,*_) in enumerate(people):
                name,_,price=catalog[i%len(catalog)]
                s.add(Order(id=1024+i,customer_id=cid,product=name,size="L" if i==0 else "M",status="delivered" if i==0 else "shipped",total=price))
            s.flush()
            issues=["Replacement delivery delayed","Sizing inquiry","Damaged item","Shipping update"]
            for i in range(20):
                cid=people[i%6][0]
                s.add(Ticket(customer_id=cid,order_id=1024+i%6,issue=issues[i%4],category="Delivery" if i%4==0 else "Support",priority="High" if i==0 else "Normal",status="Open" if i<4 else "Resolved" if i<14 else "Pending"))
            for i,(category,line) in enumerate(records):
                s.add(MemoryRecord(customer_id="CUST-1024",category=category,text=line,created=now()-timedelta(days=6-i)))
            for cid, name,_ in people[1:5]:
                s.add(MemoryRecord(customer_id=cid,category="Preference",text=f"{name} prefers email delivery updates."))
            s.commit()
            print("Seeded local demo: 6 customers, 4 open tickets, 10 resolved tickets, 10 local memory records.")
        else:
            print("Local demo already seeded; existing data preserved.")
        if cloud:
            if not (os.getenv("HINDSIGHT_API_KEY") and os.getenv("HINDSIGHT_BASE_URL")):
                raise SystemExit("Cloud seed requires HINDSIGHT_API_KEY and HINDSIGHT_BASE_URL")
            for u in s.query(Customer).filter_by(role="customer"):
                memory.create_bank(u.bank_id)
                for r in s.query(MemoryRecord).filter_by(customer_id=u.id):
                    memory.retain(u.bank_id,r.text)
            print("Cloud seed completed (rerunning may duplicate retained memories).")

if __name__ == "__main__":
    seed("--cloud" in sys.argv)
=======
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
>>>>>>> 25e46239e8dbb02cbaa6e8d28813d066e1ebe764
