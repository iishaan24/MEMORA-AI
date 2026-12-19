import os
from contextlib import contextmanager
from hindsight_client import Hindsight

@contextmanager
def client():
<<<<<<< HEAD
    c = Hindsight(base_url=os.environ["HINDSIGHT_BASE_URL"], api_key=os.environ["HINDSIGHT_API_KEY"], timeout=15.0)
=======
    c = Hindsight(base_url=os.environ["HINDSIGHT_BASE_URL"], api_key=os.environ["HINDSIGHT_API_KEY"], timeout=60.0)
>>>>>>> 25e46239e8dbb02cbaa6e8d28813d066e1ebe764
    try:
        yield c
    finally:
        c.close()

def create_bank(bank):
    with client() as c:
        c.create_bank(bank_id=bank, name=bank)

def retain(bank, content):
    with client() as c:
        c.retain(bank_id=bank, content=content)

def recall(bank, query):
    with client() as c:
        return [r.text for r in c.recall(bank_id=bank, query=query).results]

def reflect(bank, query):
    with client() as c:
        return c.reflect(bank_id=bank, query=query).text
