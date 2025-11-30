from sqlalchemy import Column, Integer, String, Numeric, Boolean, DateTime, CheckConstraint
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base

class Subscription(Base):
    __tablename__ = "subscriptions"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    price = Column(Numeric(10, 2), nullable=False)
    interval_value = Column(Integer, nullable=False)
    interval_unit = Column(String, nullable=False)
    category = Column(String, nullable=True)
    payment_method = Column(String, nullable=True)
    currency = Column(String, default="INR")
    tax_rate = Column(Numeric(5, 2), default=0)
    is_cancelled = Column(Boolean, default=False)
    cancellation_date = Column(DateTime, nullable=True)
    cancellation_reason = Column(String, nullable=True)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

    transactions = relationship("Transaction", back_populates="subscription", cascade="all, delete-orphan")
    pause_periods = relationship("PausePeriod", back_populates="subscription", cascade="all, delete-orphan")

    __table_args__ = (
        CheckConstraint("interval_unit IN ('days', 'weeks', 'months', 'years')", name="check_interval_unit"),
    )
