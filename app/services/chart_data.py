from typing import List, Dict
from datetime import datetime, timedelta
from collections import defaultdict
from decimal import Decimal
from app.models.subscription import Subscription
from app.models.transaction import Transaction
from app.services.cost_calculation import CostCalculationService

class ChartDataService:
    @staticmethod
    def get_pie_chart_data(subscriptions: List[Subscription]) -> Dict:
        """Generate pie chart data for spending per subscription"""
        labels = []
        data = []
        
        for sub in subscriptions:
            if not sub.is_cancelled:
                monthly_cost = float(CostCalculationService.calculate_monthly_cost(sub))
                labels.append(sub.name)
                data.append(monthly_cost)
        
        return {
            "labels": labels,
            "datasets": [{
                "data": data,
                "label": "Monthly Cost"
            }]
        }

    @staticmethod
    def get_bar_chart_data(subscriptions: List[Subscription]) -> Dict:
        """Generate bar chart data for monthly cost per subscription"""
        labels = []
        data = []
        
        for sub in subscriptions:
            if not sub.is_cancelled:
                monthly_cost = float(CostCalculationService.calculate_monthly_cost(sub))
                labels.append(sub.name)
                data.append(monthly_cost)
        
        return {
            "labels": labels,
            "datasets": [{
                "label": "Monthly Cost",
                "data": data
            }]
        }

    @staticmethod
    def get_trend_chart_data(transactions: List[Transaction], start_date: datetime = None, end_date: datetime = None) -> Dict:
        """Generate trend chart data for spending over time"""
        if not transactions:
            return {"labels": [], "datasets": [{"label": "Total Spending", "data": []}]}
        
        # Group transactions by month
        monthly_spending = defaultdict(Decimal)
        
        for trans in transactions:
            month_key = trans.date.strftime("%Y-%m")
            monthly_spending[month_key] += Decimal(str(trans.amount))
        
        # Sort by date
        sorted_months = sorted(monthly_spending.keys())
        
        labels = sorted_months
        data = [float(monthly_spending[month]) for month in sorted_months]
        
        return {
            "labels": labels,
            "datasets": [{
                "label": "Total Spending",
                "data": data
            }]
        }
