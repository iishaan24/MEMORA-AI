"""Explicit opt-in live calls. A temporary test bank is used, not customer data."""
import os, sys, time, uuid
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"backend"))
from dotenv import load_dotenv
load_dotenv(Path(__file__).resolve().parents[1]/"backend"/".env")
from app import agent, memory

if not all(os.getenv(k) for k in ("GROQ_API_KEY","HINDSIGHT_API_KEY","HINDSIGHT_BASE_URL")):
    raise SystemExit("NOT RUN: configure all three cloud settings first.")
failures=0
try:
    answer=agent._llm(messages=[{"role":"user","content":"Reply with the word READY."}])
    assert answer.content and "READY" in answer.content.upper()
    print("PASS real Groq generation")
except Exception as exc:
    failures+=1; print("FAIL real Groq:",type(exc).__name__)
bank="memora-test-"+uuid.uuid4().hex
created=False
try:
    memory.create_bank(bank); created=True; print("PASS Hindsight create bank")
    memory.retain(bank,"The fictional customer prefers a violet coat in size XL.")
    print("PASS Hindsight retain")
    for _ in range(12):
        result=memory.recall(bank,"What coat color and size does the customer prefer?")
        if any("violet" in x.lower() and "xl" in x.lower() for x in result):break
        time.sleep(5)
    else: raise AssertionError("Retained fact not recalled")
    print("PASS Hindsight recall")
    summary=memory.reflect(bank,"What coat color and size does the fictional customer prefer?")
    assert "violet" in summary.lower() and "xl" in summary.lower()
    print("PASS Hindsight reflect")
except Exception as exc:
    failures+=1; print("FAIL real Hindsight:",type(exc).__name__)
finally:
    if created:
        try:
            with memory.client() as c: c.delete_bank(bank_id=bank)
            print("Temporary bank removed")
        except Exception:
            print("Temporary bank may need manual removal:",bank)
raise SystemExit(bool(failures))
