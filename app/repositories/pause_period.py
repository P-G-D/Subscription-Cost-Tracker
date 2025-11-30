from sqlalchemy.orm import Session
from typing import List, Optional
from app.models.pause_period import PausePeriod
from app.schemas.pause_period import PausePeriodCreate

class PausePeriodRepository:
    @staticmethod
    def create(db: Session, pause_data: PausePeriodCreate) -> PausePeriod:
        """Create a new pause period"""
        db_pause = PausePeriod(**pause_data.model_dump())
        db.add(db_pause)
        db.commit()
        db.refresh(db_pause)
        return db_pause

    @staticmethod
    def get_by_subscription(db: Session, subscription_id: int) -> List[PausePeriod]:
        """Get all pause periods for a subscription"""
        return db.query(PausePeriod).filter(
            PausePeriod.subscription_id == subscription_id
        ).order_by(PausePeriod.start_date).all()

    @staticmethod
    def delete(db: Session, pause_id: int) -> bool:
        """Delete a pause period"""
        db_pause = db.query(PausePeriod).filter(PausePeriod.id == pause_id).first()
        if not db_pause:
            return False
        
        db.delete(db_pause)
        db.commit()
        return True
