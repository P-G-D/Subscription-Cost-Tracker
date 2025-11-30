from pydantic import BaseModel, Field
from datetime import datetime

class TransactionBase(BaseModel):
    subscription_id: int
    date: datetime
    amount: float = Field(..., gt=0)

class TransactionCreate(TransactionBase):
    pass

class TransactionResponse(TransactionBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True
