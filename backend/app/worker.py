# ...existing code...
import os
from typing import Dict, Any
from redis import Redis
from rq import Queue
from .db import SessionLocal
from .crud import get_ticket, update_ticket
from .llm import call_llm_for_classification

redis_conn = Redis(host=os.getenv("REDIS_HOST", "redis"), port=int(os.getenv("REDIS_PORT", "6379")))
q = Queue("tickets", connection=redis_conn)

__all__ = ["q", "classify_ticket"]

def classify_ticket(ticket_id: int) -> Dict[str, Any]:
    db = SessionLocal()
    try:
        t = get_ticket(db, ticket_id)
        if not t:
            return {"error": "not found"}
        res = call_llm_for_classification(t.title, t.description)
        update_ticket(db, t, category=res.get("category"), priority=res.get("priority"), meta=res)
        return res
    finally:
        db.close()
# ...existing code...