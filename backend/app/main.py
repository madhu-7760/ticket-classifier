# ...existing code...
from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from typing import List, Optional
from sqlalchemy.orm import Session
from .db import Base, engine, get_db
from . import models, crud, schemas
from redis import Redis
from rq import Queue
import os

# ensure models are imported so SQLAlchemy knows about them when creating tables
models  # noqa: F401

# create tables (quick-start). Use Alembic for production migrations.
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Ticket Classifier")
@app.get("/health")
def health():
    return {"status": "ok"}


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

redis_conn: Redis = Redis(host=os.getenv("REDIS_HOST", "redis"), port=int(os.getenv("REDIS_PORT", "6379")))
q: Queue = Queue("tickets", connection=redis_conn)


@app.post("/tickets", response_model=schemas.TicketOut)
def create_ticket(ticket_in: schemas.TicketCreate, db: Session = Depends(get_db)):
    t = crud.create_ticket(db, ticket_in)
    try:
        q.enqueue("app.worker.classify_ticket", t.id)
    except Exception:
        # don't block ticket creation if queueing fails
        pass
    return t


@app.get("/tickets", response_model=List[schemas.TicketOut])
def list_tickets(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return crud.list_tickets(db, skip=skip, limit=limit)


@app.post("/tickets/{ticket_id}/override", response_model=schemas.TicketOut)
def override(ticket_id: int, category: Optional[str] = None, priority: Optional[str] = None, db: Session = Depends(get_db)):
    t = crud.get_ticket(db, ticket_id)
    if not t:
        raise HTTPException(status_code=404, detail="ticket not found")
    t = crud.update_ticket(db, t, category=category, priority=priority)
    return t
# ...existing code...