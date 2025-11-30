from pydantic import BaseModel, Field, field_validator
from typing import Optional, Literal
from datetime import datetime
from decimal import Decimal

class SubscriptionBase(BaseModel):
    name: str = Field(..., min_length=1)
    price: float = Field(..., gt=0)
    interval_value: int = Field(..., ge=1)
    interval_unit: Literal['days', 'weeks', 'months', 'years']
    category: Optional[str] = None
    payment_method: Optional[str] = None
    currency: str = "INR"
    tax_rate: Optional[float] = Field(default=0, ge=0, le=100)

class SubscriptionCreate(SubscriptionBase):
    pass

class SubscriptionUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=1)
    price: Optional[float] = Field(None, gt=0)
    interval_value: Optional[int] = Field(None, ge=1)
    interval_unit: Optional[Literal['days', 'weeks', 'months', 'years']] = None
    category: Optional[str] = None
    payment_method: Optional[str] = None
    currency: Optional[str] = None
    tax_rate: Optional[float] = Field(None, ge=0, le=100)

class SubscriptionResponse(SubscriptionBase):
    id: int
    is_cancelled: bool
    cancellation_date: Optional[datetime]
    cancellation_reason: Optional[str]
    created_at: datetime
    updated_at: datetime
    daily_cost: float
    weekly_cost: float
    monthly_cost: float
    yearly_cost: float
    total_spent: float

    class Config:
        from_attributes = True

class SubscriptionCancellation(BaseModel):
    reason: Optional[str] = None
