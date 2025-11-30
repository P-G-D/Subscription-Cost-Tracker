from sqlalchemy.orm import Session
from typing import List
from datetime import datetime
from app.models.transaction import Transaction
from app.schemas.transaction import TransactionCreate

class TransactionRepository:
    @staticmethod
    def create(db: Session, transaction_data: TransactionCreate) -> Transaction:
        """Create a new transaction"""
        db_transaction = Transaction(**transaction_data.model_dump())
        db.add(db_transaction)
        db.commit()
        db.refresh(db_transaction)
        return db_transaction

    @staticmethod
    def get_by_subscription(db: Session, subscription_id: int) -> List[Transaction]:
        """Get all transactions for a subscription"""
        return db.query(Transaction).filter(
            Transaction.subscription_id == subscription_id
        ).order_by(Transaction.date.desc()).all()

    @staticmethod
    def get_by_date_range(db: Session, start_date: datetime, end_date: datetime) -> List[Transaction]:
        """Get transactions within a date range"""
        return db.query(Transaction).filter(
            Transaction.date >= start_date,
            Transaction.date <= end_date
        ).order_by(Transaction.date.desc()).all()

    @staticmethod
    def get_by_month(db: Session, year: int, month: int) -> List[Transaction]:
        """Get transactions for a specific month"""
        from calendar import monthrange
        start_date = datetime(year, month, 1)
        last_day = monthrange(year, month)[1]
        end_date = datetime(year, month, last_day, 23, 59, 59)
        
        return TransactionRepository.get_by_date_range(db, start_date, end_date)

    @staticmethod
    def get_by_year(db: Session, year: int) -> List[Transaction]:
        """Get transactions for a specific year"""
        start_date = datetime(year, 1, 1)
        end_date = datetime(year, 12, 31, 23, 59, 59)
        
        return TransactionRepository.get_by_date_range(db, start_date, end_date)

    @staticmethod
    def get_all(db: Session) -> List[Transaction]:
        """Get all transactions"""
        return db.query(Transaction).order_by(Transaction.date.desc()).all()
