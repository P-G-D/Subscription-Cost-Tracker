from decimal import Decimal
from datetime import datetime
from typing import List
from app.models.subscription import Subscription
from app.models.pause_period import PausePeriod

class CostCalculationService:
    # Constants for time conversions
    DAYS_PER_YEAR = Decimal("365.25")
    DAYS_PER_MONTH = DAYS_PER_YEAR / Decimal("12")  # ~30.4375
    DAYS_PER_WEEK = Decimal("7")

    @staticmethod
    def _get_days_per_interval_unit(interval_unit: str) -> Decimal:
        """Convert interval unit to days"""
        mapping = {
            'days': Decimal("1"),
            'weeks': CostCalculationService.DAYS_PER_WEEK,
            'months': CostCalculationService.DAYS_PER_MONTH,
            'years': CostCalculationService.DAYS_PER_YEAR
        }
        return mapping.get(interval_unit, Decimal("1"))

    @staticmethod
    def calculate_daily_cost(subscription: Subscription, pause_periods: List[PausePeriod] = None) -> Decimal:
        """Calculate daily cost for a subscription"""
        price = Decimal(str(subscription.price))
        interval_value = Decimal(str(subscription.interval_value))
        days_per_unit = CostCalculationService._get_days_per_interval_unit(subscription.interval_unit)
        
        # Base daily cost
        daily_cost = price / (interval_value * days_per_unit)
        
        # Apply tax if present
        if subscription.tax_rate:
            tax_rate = Decimal(str(subscription.tax_rate))
            daily_cost = CostCalculationService.apply_tax(daily_cost, tax_rate)
        
        return daily_cost

    @staticmethod
    def calculate_weekly_cost(subscription: Subscription, pause_periods: List[PausePeriod] = None) -> Decimal:
        """Calculate weekly cost for a subscription"""
        daily_cost = CostCalculationService.calculate_daily_cost(subscription, pause_periods)
        return daily_cost * CostCalculationService.DAYS_PER_WEEK

    @staticmethod
    def calculate_monthly_cost(subscription: Subscription, pause_periods: List[PausePeriod] = None) -> Decimal:
        """Calculate monthly cost for a subscription"""
        daily_cost = CostCalculationService.calculate_daily_cost(subscription, pause_periods)
        return daily_cost * CostCalculationService.DAYS_PER_MONTH

    @staticmethod
    def calculate_yearly_cost(subscription: Subscription, pause_periods: List[PausePeriod] = None) -> Decimal:
        """Calculate yearly cost for a subscription"""
        daily_cost = CostCalculationService.calculate_daily_cost(subscription, pause_periods)
        return daily_cost * CostCalculationService.DAYS_PER_YEAR

    @staticmethod
    def calculate_total_spent(transactions) -> Decimal:
        """Calculate total amount spent from transactions"""
        return sum(Decimal(str(t.amount)) for t in transactions)

    @staticmethod
    def apply_tax(amount: Decimal, tax_rate: Decimal) -> Decimal:
        """Apply tax rate to an amount"""
        return amount * (Decimal("1") + tax_rate / Decimal("100"))
