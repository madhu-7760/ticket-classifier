# ...existing code...
from sqlalchemy import Column, Integer, String, Text, DateTime, JSON, text
from sqlalchemy.sql import func
from .db import Base

class Ticket(Base):
    __tablename__ = "tickets"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=False)
    category = Column(String(100), nullable=True)
    priority = Column(String(20), nullable=True)
    status = Column(String(20), nullable=False, server_default=text("'open'"))
    created_at = Column(DateTime, server_default=func.now(), nullable=False)
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now(), nullable=False)
    meta = Column(JSON, nullable=True)
# ...existing code...