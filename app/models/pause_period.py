from sqlalchemy import Column, Integer, DateTime, ForeignKey, CheckConstraint
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base

class PausePeriod(Base):
    __tablename__ = "pause_periods"

    id = Column(Integer, primary_key=True, index=True)
    subscription_id = Column(Integer, ForeignKey("subscriptions.id", ondelete="CASCADE"), nullable=False, index=True)
    start_date = Column(DateTime, nullable=False)
    end_date = Column(DateTime, nullable=False)
    created_at = Column(DateTime, server_default=func.now())

    subscription = relationship("Subscription", back_populates="pause_periods")

    __table_args__ = (
        CheckConstraint("end_date > start_date", name="check_pause_period_dates"),
    )
