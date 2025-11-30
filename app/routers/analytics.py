from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from typing import Optional
from datetime import datetime
from app.database import get_db
from app.repositories.subscription import SubscriptionRepository
from app.repositories.transaction import TransactionRepository
from app.services.aggregation import AggregationService
from app.services.chart_data import ChartDataService

router = APIRouter()

@router.get("/totals")
def get_totals(db: Session = Depends(get_db)):
    """Get aggregate spending totals"""
    subscriptions = SubscriptionRepository.get_all(db, include_cancelled=False)
    
    return {
        "daily": {k: float(v) for k, v in AggregationService.get_total_daily_spend(subscriptions).items()},
        "weekly": {k: float(v) for k, v in AggregationService.get_total_weekly_spend(subscriptions).items()},
        "monthly": {k: float(v) for k, v in AggregationService.get_total_monthly_spend(subscriptions).items()},
        "yearly": {k: float(v) for k, v in AggregationService.get_total_yearly_spend(subscriptions).items()}
    }

@router.get("/comparison")
def get_comparison(db: Session = Depends(get_db)):
    """Get spending comparison across subscriptions"""
    subscriptions = SubscriptionRepository.get_all(db, include_cancelled=False)
    
    comparison = []
    for sub in subscriptions:
        from app.services.cost_calculation import CostCalculationService
        comparison.append({
            "id": sub.id,
            "name": sub.name,
            "daily": float(CostCalculationService.calculate_daily_cost(sub)),
            "weekly": float(CostCalculationService.calculate_weekly_cost(sub)),
            "monthly": float(CostCalculationService.calculate_monthly_cost(sub)),
            "yearly": float(CostCalculationService.calculate_yearly_cost(sub)),
            "currency": sub.currency
        })
    
    return comparison

@router.get("/charts/pie")
def get_pie_chart(db: Session = Depends(get_db)):
    """Get pie chart data"""
    subscriptions = SubscriptionRepository.get_all(db, include_cancelled=False)
    return ChartDataService.get_pie_chart_data(subscriptions)

@router.get("/charts/bar")
def get_bar_chart(db: Session = Depends(get_db)):
    """Get bar chart data"""
    subscriptions = SubscriptionRepository.get_all(db, include_cancelled=False)
    return ChartDataService.get_bar_chart_data(subscriptions)

@router.get("/charts/trend")
def get_trend_chart(db: Session = Depends(get_db)):
    """Get trend chart data"""
    transactions = TransactionRepository.get_all(db)
    return ChartDataService.get_trend_chart_data(transactions)
