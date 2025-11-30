from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.schemas.pause_period import PausePeriodCreate, PausePeriodResponse
from app.repositories.pause_period import PausePeriodRepository
from app.repositories.subscription import SubscriptionRepository

router = APIRouter()

@router.post("/", response_model=PausePeriodResponse)
def create_pause_period(pause_period: PausePeriodCreate, db: Session = Depends(get_db)):
    """Create a new pause period"""
    # Verify subscription exists
    subscription = SubscriptionRepository.get_by_id(db, pause_period.subscription_id)
    if not subscription:
        raise HTTPException(status_code=400, detail="Subscription not found")
    
    try:
        db_pause = PausePeriodRepository.create(db, pause_period)
        return db_pause
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/subscription/{subscription_id}", response_model=List[PausePeriodResponse])
def get_subscription_pause_periods(subscription_id: int, db: Session = Depends(get_db)):
    """Get all pause periods for a subscription"""
    return PausePeriodRepository.get_by_subscription(db, subscription_id)

@router.delete("/{pause_id}")
def delete_pause_period(pause_id: int, db: Session = Depends(get_db)):
    """Delete a pause period"""
    success = PausePeriodRepository.delete(db, pause_id)
    if not success:
        raise HTTPException(status_code=404, detail="Pause period not found")
    return {"message": "Pause period deleted successfully"}
