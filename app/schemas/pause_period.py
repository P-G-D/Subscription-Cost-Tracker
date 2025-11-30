from pydantic import BaseModel, model_validator
from datetime import datetime

class PausePeriodBase(BaseModel):
    subscription_id: int
    start_date: datetime
    end_date: datetime

    @model_validator(mode='after')
    def validate_dates(self):
        if self.end_date <= self.start_date:
            raise ValueError('End date must be after start date')
        return self

class PausePeriodCreate(PausePeriodBase):
    pass

class PausePeriodResponse(PausePeriodBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True
