from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from io import StringIO
from app.database import get_db
from app.repositories.subscription import SubscriptionRepository
from app.repositories.transaction import TransactionRepository
from app.services.export import ExportService

router = APIRouter()

@router.get("/csv")
def export_csv(db: Session = Depends(get_db)):
    """Export subscriptions and transactions as CSV"""
    subscriptions = SubscriptionRepository.get_all(db, include_cancelled=True)
    transactions = TransactionRepository.get_all(db)
    
    if not subscriptions and not transactions:
        return {"message": "No data available to export"}
    
    csv_content = ExportService.generate_csv(subscriptions, transactions)
    
    return StreamingResponse(
        iter([csv_content]),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=subscription_export.csv"}
    )
