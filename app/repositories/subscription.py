from sqlalchemy.orm import Session
from typing import List, Optional
from app.models.subscription import Subscription
from app.schemas.subscription import SubscriptionCreate, SubscriptionUpdate

class SubscriptionRepository:
    @staticmethod
    def create(db: Session, subscription_data: SubscriptionCreate) -> Subscription:
        """Create a new subscription"""
        db_subscription = Subscription(**subscription_data.model_dump())
        db.add(db_subscription)
        db.commit()
        db.refresh(db_subscription)
        return db_subscription

    @staticmethod
    def get_by_id(db: Session, subscription_id: int) -> Optional[Subscription]:
        """Get subscription by ID"""
        return db.query(Subscription).filter(Subscription.id == subscription_id).first()

    @staticmethod
    def get_all(db: Session, category: Optional[str] = None, include_cancelled: bool = False) -> List[Subscription]:
        """Get all subscriptions with optional filters"""
        query = db.query(Subscription)
        
        if not include_cancelled:
            query = query.filter(Subscription.is_cancelled == False)
        
        if category:
            query = query.filter(Subscription.category == category)
        
        return query.all()

    @staticmethod
    def update(db: Session, subscription_id: int, subscription_data: SubscriptionUpdate) -> Optional[Subscription]:
        """Update a subscription"""
        db_subscription = SubscriptionRepository.get_by_id(db, subscription_id)
        if not db_subscription:
            return None
        
        update_data = subscription_data.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            setattr(db_subscription, key, value)
        
        db.commit()
        db.refresh(db_subscription)
        return db_subscription

    @staticmethod
    def delete(db: Session, subscription_id: int) -> bool:
        """Delete a subscription"""
        db_subscription = SubscriptionRepository.get_by_id(db, subscription_id)
        if not db_subscription:
            return False
        
        db.delete(db_subscription)
        db.commit()
        return True

    @staticmethod
    def search(db: Session, query: str) -> List[Subscription]:
        """Search subscriptions by name"""
        return db.query(Subscription).filter(
            Subscription.name.ilike(f"%{query}%")
        ).all()

    @staticmethod
    def cancel(db: Session, subscription_id: int, reason: Optional[str] = None) -> Optional[Subscription]:
        """Cancel a subscription"""
        from datetime import datetime
        db_subscription = SubscriptionRepository.get_by_id(db, subscription_id)
        if not db_subscription:
            return None
        
        db_subscription.is_cancelled = True
        db_subscription.cancellation_date = datetime.now()
        db_subscription.cancellation_reason = reason
        
        db.commit()
        db.refresh(db_subscription)
        return db_subscription
    
    @staticmethod
    def reactivate(db: Session, subscription_id: int) -> Optional[Subscription]:
        """Reactivate a cancelled subscription"""
        db_subscription = SubscriptionRepository.get_by_id(db, subscription_id)
        if not db_subscription:
            return None
        
        db_subscription.is_cancelled = False
        db_subscription.cancellation_date = None
        db_subscription.cancellation_reason = None
        
        db.commit()
        db.refresh(db_subscription)
        return db_subscription
