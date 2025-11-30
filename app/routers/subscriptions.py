from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime
from app.database import get_db
from app.schemas.subscription import SubscriptionCreate, SubscriptionUpdate, SubscriptionResponse, SubscriptionCancellation
from app.repositories.subscription import SubscriptionRepository
from app.repositories.transaction import TransactionRepository

from app.services.cost_calculation import CostCalculationService

router = APIRouter()

def enrich_subscription(db_subscription, db: Session) -> dict:
    """Enrich subscription with calculated costs and total spent"""
    transactions = TransactionRepository.get_by_subscription(db, db_subscription.id)
    return {
        **db_subscription.__dict__,
        "daily_cost": float(CostCalculationService.calculate_daily_cost(db_subscription)),
        "weekly_cost": float(CostCalculationService.calculate_weekly_cost(db_subscription)),
        "monthly_cost": float(CostCalculationService.calculate_monthly_cost(db_subscription)),
        "yearly_cost": float(CostCalculationService.calculate_yearly_cost(db_subscription)),
        "total_spent": float(CostCalculationService.calculate_total_spent(transactions))
    }

@router.post("/", response_model=SubscriptionResponse)
def create_subscription(subscription: SubscriptionCreate, db: Session = Depends(get_db)):
    """Create a new subscription"""
    try:
        db_subscription = SubscriptionRepository.create(db, subscription)
        return enrich_subscription(db_subscription, db)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/", response_model=List[SubscriptionResponse])
def list_subscriptions(
    category: Optional[str] = None,
    include_cancelled: bool = False,
    db: Session = Depends(get_db)
):
    """List all subscriptions with optional filters"""
    subscriptions = SubscriptionRepository.get_all(db, category=category, include_cancelled=include_cancelled)
    return [enrich_subscription(sub, db) for sub in subscriptions]

@router.get("/search", response_model=List[SubscriptionResponse])
def search_subscriptions(q: str, db: Session = Depends(get_db)):
    """Search subscriptions by name"""
    subscriptions = SubscriptionRepository.search(db, q)
    return [enrich_subscription(sub, db) for sub in subscriptions]

@router.delete("/all")
def delete_all_data(db: Session = Depends(get_db)):
    """Delete all subscriptions, transactions, pause periods, and trial periods"""
    from app.models.subscription import Subscription
    
    # Delete all data (cascade will handle related records)
    db.query(Subscription).delete()
    db.commit()
    
    return {"message": "All data deleted successfully", "warning": "This action cannot be undone"}

@router.get("/{subscription_id}", response_model=SubscriptionResponse)
def get_subscription(subscription_id: int, db: Session = Depends(get_db)):
    """Get a specific subscription"""
    db_subscription = SubscriptionRepository.get_by_id(db, subscription_id)
    if not db_subscription:
        raise HTTPException(status_code=404, detail="Subscription not found")
    return enrich_subscription(db_subscription, db)

@router.put("/{subscription_id}", response_model=SubscriptionResponse)
def update_subscription(subscription_id: int, subscription: SubscriptionUpdate, db: Session = Depends(get_db)):
    """Update a subscription"""
    db_subscription = SubscriptionRepository.update(db, subscription_id, subscription)
    if not db_subscription:
        raise HTTPException(status_code=404, detail="Subscription not found")
    return enrich_subscription(db_subscription, db)

@router.delete("/{subscription_id}")
def delete_subscription(subscription_id: int, db: Session = Depends(get_db)):
    """Delete a subscription"""
    success = SubscriptionRepository.delete(db, subscription_id)
    if not success:
        raise HTTPException(status_code=404, detail="Subscription not found")
    return {"message": "Subscription deleted successfully"}

@router.post("/{subscription_id}/cancel", response_model=SubscriptionResponse)
def cancel_subscription(subscription_id: int, cancellation: SubscriptionCancellation, db: Session = Depends(get_db)):
    """Cancel a subscription"""
    db_subscription = SubscriptionRepository.cancel(db, subscription_id, cancellation.reason)
    if not db_subscription:
        raise HTTPException(status_code=404, detail="Subscription not found")
    return enrich_subscription(db_subscription, db)

@router.post("/{subscription_id}/reactivate", response_model=SubscriptionResponse)
def reactivate_subscription(subscription_id: int, db: Session = Depends(get_db)):
    """Reactivate a cancelled subscription"""
    db_subscription = SubscriptionRepository.reactivate(db, subscription_id)
    if not db_subscription:
        raise HTTPException(status_code=404, detail="Subscription not found")
    return enrich_subscription(db_subscription, db)


