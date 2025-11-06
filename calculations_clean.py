"""
Financial Calculations for Budget buds
Business logic for savings calculations and projections
"""

import math

class SavingsCalculator:
    """
    Class to handle savings calculations and projections
    """

    def __init__(self, current_savings, monthly_savings, savings_goal):
        self.current_savings = current_savings
        self.monthly_savings = monthly_savings
        self.savings_goal = savings_goal

    def months_to_goal(self):
        """
        Calculate the number of months needed to reach the savings goal

        Returns:
            Number of months to reach goal
        """
        if self.monthly_savings <= 0:
            return float('inf')

        amount_needed = self.savings_goal - self.current_savings

        if amount_needed <= 0:
            return 0

        months = math.ceil(amount_needed / self.monthly_savings)
        return months

    def generate_projection(self, months):
        """
        Generate a month-by-month savings projection

        Args:
            months: Number of months to project

        Returns:
            List with monthly projection data
        """
        projection_data = []

        for month in range(months + 1):
            savings = self.current_savings + (self.monthly_savings * month)
            progress_percentage = min(100, (savings/self.savings_goal*100)) if self.savings_goal > 0 else 0
            projection_data.append({
                'Month': month,
                'Savings': round(savings, 2),
                'Goal Progress': f"{progress_percentage:.1f}%"
            })

        return projection_data

    def calculate_required_monthly_savings(self, target_months):
        """
        Calculate the monthly savings required to reach goal in target months

        Args:
            target_months: Desired number of months to reach goal

        Returns:
            Required monthly savings amount
        """
        if target_months <= 0:
            return float('inf')

        amount_needed = self.savings_goal - self.current_savings

        if amount_needed <= 0:
            return 0

        return amount_needed / target_months

    def compound_interest_projection(self, annual_rate, years):
        """
        Calculate compound interest growth over time

        Args:
            annual_rate: Annual interest rate (percentage)
            years: Number of years to project

        Returns:
            Dictionary with final amounts
        """
        monthly_rate = annual_rate / 100 / 12
        months = years * 12

        # Future value of initial principal
        future_principal = self.current_savings * (1 + monthly_rate) ** months

        # Future value of monthly contributions
        if monthly_rate > 0:
            future_contributions = self.monthly_savings * (((1 + monthly_rate) ** months - 1) / monthly_rate)
        else:
            future_contributions = self.monthly_savings * months

        total_future = future_principal + future_contributions
        total_invested = self.current_savings + (self.monthly_savings * months)
        total_interest = total_future - total_invested

        return {
            'total_invested': round(total_invested, 2),
            'total_interest': round(total_interest, 2),
            'future_value': round(total_future, 2),
            'monthly_rate': monthly_rate,
            'months': months
        }