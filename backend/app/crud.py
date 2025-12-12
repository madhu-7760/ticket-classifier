# ...existing code...
from typing import List, Optional
from sqlalchemy.orm import Session
from . import models, schemas

def create_ticket(db: Session, ticket_in: schemas.TicketCreate) -> models.Ticket:
    data = ticket_in.dict(exclude_unset=True)
    t = models.Ticket(**data)
    db.add(t)
    db.commit()
    db.refresh(t)
    return t

def get_ticket(db: Session, ticket_id: int) -> Optional[models.Ticket]:
    return db.query(models.Ticket).filter(models.Ticket.id == ticket_id).first()

def list_tickets(db: Session, skip: int = 0, limit: int = 100) -> List[models.Ticket]:
    return db.query(models.Ticket).offset(skip).limit(limit).all()

def update_ticket(db: Session, ticket: models.Ticket, **fields) -> models.Ticket:
    for k, v in fields.items():
        setattr(ticket, k, v)
    db.add(ticket)
    db.commit()
    db.refresh(ticket)
    return ticket
# ...existing code...