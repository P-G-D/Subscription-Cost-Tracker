from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime
from app.database import get_db
from app.schemas.transaction import TransactionCreate, TransactionResponse
from app.repositories.transaction import TransactionRepository
from app.repositories.subscription import SubscriptionRepository
from app.models.transaction import Transaction

router = APIRouter()

@router.post("/", response_model=TransactionResponse)
def create_transaction(transaction: TransactionCreate, db: Session = Depends(get_db)):
    """Create a new transaction"""
    # Verify subscription exists
    subscription = SubscriptionRepository.get_by_id(db, transaction.subscription_id)
    if not subscription:
        raise HTTPException(status_code=400, detail="Subscription not found")
    
    try:
        db_transaction = TransactionRepository.create(db, transaction)
        return db_transaction
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/", response_model=List[TransactionResponse])
def list_transactions(
    subscription_id: Optional[int] = None,
    year: Optional[int] = None,
    month: Optional[int] = None,
    db: Session = Depends(get_db)
):
    """List transactions with optional filters"""
    if subscription_id:
        transactions = TransactionRepository.get_by_subscription(db, subscription_id)
    elif year and month:
        transactions = TransactionRepository.get_by_month(db, year, month)
    elif year:
        transactions = TransactionRepository.get_by_year(db, year)
    else:
        transactions = TransactionRepository.get_all(db)
    
    return transactions

@router.get("/by-subscription/{subscription_id}", response_model=List[TransactionResponse])
def get_subscription_transactions(subscription_id: int, db: Session = Depends(get_db)):
    """Get all transactions for a subscription"""
    return TransactionRepository.get_by_subscription(db, subscription_id)

@router.get("/subscription/{subscription_id}", response_model=List[TransactionResponse])
def get_subscription_transactions_legacy(subscription_id: int, db: Session = Depends(get_db)):
    """Get all transactions for a subscription (legacy endpoint)"""
    return TransactionRepository.get_by_subscription(db, subscription_id)

@router.get("/{transaction_id}", response_model=TransactionResponse)
def get_transaction(transaction_id: int, db: Session = Depends(get_db)):
    """Get a specific transaction"""
    transaction = db.query(Transaction).filter(Transaction.id == transaction_id).first()
    if not transaction:
        raise HTTPException(status_code=404, detail="Transaction not found")
    return transaction

@router.put("/{transaction_id}", response_model=TransactionResponse)
def update_transaction(transaction_id: int, transaction_data: TransactionCreate, db: Session = Depends(get_db)):
    """Update a transaction"""
    db_transaction = db.query(Transaction).filter(Transaction.id == transaction_id).first()
    if not db_transaction:
        raise HTTPException(status_code=404, detail="Transaction not found")
    
    # Verify subscription exists
    subscription = SubscriptionRepository.get_by_id(db, transaction_data.subscription_id)
    if not subscription:
        raise HTTPException(status_code=400, detail="Subscription not found")
    
    db_transaction.subscription_id = transaction_data.subscription_id
    db_transaction.date = transaction_data.date
    db_transaction.amount = transaction_data.amount
    
    db.commit()
    db.refresh(db_transaction)
    return db_transaction

@router.delete("/{transaction_id}")
def delete_transaction(transaction_id: int, db: Session = Depends(get_db)):
    """Delete a transaction"""
    db_transaction = db.query(Transaction).filter(Transaction.id == transaction_id).first()
    if not db_transaction:
        raise HTTPException(status_code=404, detail="Transaction not found")
    
    db.delete(db_transaction)
    db.commit()
    return {"message": "Transaction deleted successfully"}
