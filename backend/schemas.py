# backend/schemas.py (Pydantic v1/v2 compatible)
from __future__ import annotations

import pydantic
from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List
from datetime import datetime

# Compatibility flag for pydantic v1 vs v2
PYDANTIC_V2 = int(pydantic.VERSION.split(".")[0]) >= 2

# NOTE:
# Avoid touching BaseModel.Config directly (pydantic v2 removed BaseModel.Config).
# If you need arbitrary_types_allowed globally, set it per-model via model_config below.
# Example per-model: model_config = {"from_attributes": True, "arbitrary_types_allowed": True}
# Only enable that per-model if you actually require arbitrary types.

# -------------------------
# Base schemas
# -------------------------
class TicketBase(BaseModel):
    """
    Shared fields for tickets
    """
    title: str = Field(..., min_length=1, max_length=300, description="Short title of the ticket")
    description: Optional[str] = Field(None, description="Detailed description of the ticket")

    if PYDANTIC_V2:
        # pydantic v2 config (correct)
        model_config = {"from_attributes": True}
        # keep a tiny Config for libraries/code that still expect Model.Config
        class Config:
            orm_mode = True
    else:
        class Config:
            orm_mode = True
            # If you need arbitrary types in v1, you could enable:
            # arbitrary_types_allowed = True


class TicketCreate(TicketBase):
    """
    Fields accepted when creating a ticket.
    (inherits title + description)
    """
    if PYDANTIC_V2:
        model_config = {"from_attributes": True}
        class Config:
            orm_mode = True
    else:
        class Config:
            orm_mode = True


# -------------------------
# Output / API response
# -------------------------
class TicketOut(BaseModel):
    """
    Ticket representation returned by the API.
    """
    id: int
    title: str
    description: Optional[str] = None
    category: Optional[str] = None
    priority: Optional[str] = None
    status: str = Field("open", description="ticket status (open/closed/etc.)")
    created_at: datetime
    updated_at: datetime
    meta: Optional[Dict[str, Any]] = Field(None, description="Optional metadata")

    if PYDANTIC_V2:
        model_config = {"from_attributes": True}
        class Config:
            orm_mode = True
    else:
        class Config:
            orm_mode = True


class TicketList(BaseModel):
    """
    Helper wrapper for returning lists (optional).
    """
    tickets: List[TicketOut] = []

    if PYDANTIC_V2:
        model_config = {"from_attributes": True}
        class Config:
            orm_mode = True
    else:
        class Config:
            orm_mode = True
