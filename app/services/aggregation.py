from decimal import Decimal
from typing import List, Dict
from collections import defaultdict
from app.models.subscription import Subscription
from app.services.cost_calculation import CostCalculationService

class AggregationService:
    @staticmethod
    def get_total_daily_spend(subscriptions: List[Subscription]) -> Dict[str, Decimal]:
        """Calculate total daily spend grouped by currency"""
        totals = defaultdict(Decimal)
        for sub in subscriptions:
            if not sub.is_cancelled:
                daily_cost = CostCalculationService.calculate_daily_cost(sub)
                totals[sub.currency] += daily_cost
        return dict(totals)

    @staticmethod
    def get_total_weekly_spend(subscriptions: List[Subscription]) -> Dict[str, Decimal]:
        """Calculate total weekly spend grouped by currency"""
        totals = defaultdict(Decimal)
        for sub in subscriptions:
            if not sub.is_cancelled:
                weekly_cost = CostCalculationService.calculate_weekly_cost(sub)
                totals[sub.currency] += weekly_cost
        return dict(totals)

    @staticmethod
    def get_total_monthly_spend(subscriptions: List[Subscription]) -> Dict[str, Decimal]:
        """Calculate total monthly spend grouped by currency"""
        totals = defaultdict(Decimal)
        for sub in subscriptions:
            if not sub.is_cancelled:
                monthly_cost = CostCalculationService.calculate_monthly_cost(sub)
                totals[sub.currency] += monthly_cost
        return dict(totals)

    @staticmethod
    def get_total_yearly_spend(subscriptions: List[Subscription]) -> Dict[str, Decimal]:
        """Calculate total yearly spend grouped by currency"""
        totals = defaultdict(Decimal)
        for sub in subscriptions:
            if not sub.is_cancelled:
                yearly_cost = CostCalculationService.calculate_yearly_cost(sub)
                totals[sub.currency] += yearly_cost
        return dict(totals)

    @staticmethod
    def get_spending_by_category(subscriptions: List[Subscription]) -> Dict[str, Dict[str, Decimal]]:
        """Calculate spending grouped by category and currency"""
        category_totals = defaultdict(lambda: defaultdict(Decimal))
        for sub in subscriptions:
            if not sub.is_cancelled:
                category = sub.category or "Uncategorized"
                monthly_cost = CostCalculationService.calculate_monthly_cost(sub)
                category_totals[category][sub.currency] += monthly_cost
        return {cat: dict(currencies) for cat, currencies in category_totals.items()}
