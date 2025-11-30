import csv
from io import StringIO
from typing import List
from app.models.subscription import Subscription
from app.models.transaction import Transaction
from app.services.cost_calculation import CostCalculationService

class ExportService:
    @staticmethod
    def generate_csv(subscriptions: List[Subscription], transactions: List[Transaction]) -> str:
        """Generate CSV export of subscriptions and transactions"""
        output = StringIO()
        writer = csv.writer(output)
        
        # Write subscriptions section
        writer.writerow(["Subscriptions"])
        writer.writerow(["Name", "Price", "Interval", "Category", "Currency", "Daily Cost", "Weekly Cost", "Monthly Cost", "Yearly Cost", "Status"])
        
        for sub in subscriptions:
            daily_cost = float(CostCalculationService.calculate_daily_cost(sub))
            weekly_cost = float(CostCalculationService.calculate_weekly_cost(sub))
            monthly_cost = float(CostCalculationService.calculate_monthly_cost(sub))
            yearly_cost = float(CostCalculationService.calculate_yearly_cost(sub))
            status = "Cancelled" if sub.is_cancelled else "Active"
            
            writer.writerow([
                sub.name,
                float(sub.price),
                f"{sub.interval_value} {sub.interval_unit}",
                sub.category or "",
                sub.currency,
                f"{daily_cost:.2f}",
                f"{weekly_cost:.2f}",
                f"{monthly_cost:.2f}",
                f"{yearly_cost:.2f}",
                status
            ])
        
        # Write transactions section
        writer.writerow([])
        writer.writerow(["Transactions"])
        writer.writerow(["Date", "Subscription", "Amount", "Currency"])
        
        for trans in transactions:
            sub = next((s for s in subscriptions if s.id == trans.subscription_id), None)
            writer.writerow([
                trans.date.strftime("%Y-%m-%d %H:%M:%S"),
                sub.name if sub else "Unknown",
                float(trans.amount),
                sub.currency if sub else ""
            ])
        
        return output.getvalue()
