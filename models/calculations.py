"""
Financial Calculations for Budget buds
Business logic for savings calculations and projections
"""

import pandas as pd
import numpy as np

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

        months = int(np.ceil(amount_needed / self.monthly_savings))
        return months

    def generate_projection(self, months):
        """
        Generate a month-by-month savings projection

        Args:
            months: Number of months to project

        Returns:
            DataFrame with monthly projection
        """
        projection_data = []

        for month in range(months + 1):
            savings = self.current_savings + (self.monthly_savings * month)
            projection_data.append({
                'Month': month,
                'Savings': round(savings, 2),
                'Goal Progress': f"{min(100, (savings/self.savings_goal*100)) if self.savings_goal > 0 else 0:.1f}%"
            })

        return pd.DataFrame(projection_data)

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

class DebtCalculator:
    """
    Class to handle debt calculations and projections
    """

    def __init__(self, debts):
        """
        Initialize with list of debt dictionaries
        Each debt should have: name, remaining_amount, interest_rate, minimum_payment
        """
        self.debts = debts

    def calculate_debt_free_date(self, debt_id, extra_payment=0):
        """
        Calculate when a specific debt will be paid off

        Args:
            debt_id: ID of the debt to calculate for
            extra_payment: Additional monthly payment towards this debt

        Returns:
            Dictionary with payoff information
        """
        debt = next((d for d in self.debts if d['id'] == debt_id), None)

        if not debt:
            return None

        remaining_amount = debt['remaining_amount']
        interest_rate = debt['interest_rate']
        minimum_payment = debt['minimum_payment']

        if remaining_amount <= 0:
            return {'months': 0, 'total_paid': 0}

        monthly_rate = interest_rate / 100 / 12
        monthly_payment = minimum_payment + extra_payment

        if monthly_rate == 0:
            # Simple loan - no interest
            months = remaining_amount / monthly_payment if monthly_payment > 0 else float('inf')
        else:
            # Calculate months using loan amortization formula
            if monthly_rate >= 1:
                return {'months': float('inf'), 'total_paid': float('inf')}

            months = -np.log(1 - (remaining_amount * monthly_rate) / monthly_payment) / np.log(1 + monthly_rate) if monthly_payment > remaining_amount * monthly_rate else float('inf')

        months = int(np.ceil(months)) if months != float('inf') else float('inf')
        total_paid = monthly_payment * months

        return {
            'months': months,
            'total_paid': round(total_paid, 2),
            'monthly_payment': monthly_payment
        }

    def debt_snowball_projection(self, extra_payment=0):
        """
        Calculate debt payoff using debt snowball method

        Args:
            extra_payment: Total extra payment to distribute to debts

        Returns:
            Dictionary with payoff timeline
        """
        debts = sorted(self.debts, key=lambda x: x['remaining_amount'])
        projection = []
        current_extra = extra_payment

        for i, debt in enumerate(debts):
            payoff_info = self.calculate_debt_free_date(debt['id'], current_extra)

            projection.append({
                'debt_name': debt['name'],
                'months_to_payoff': payoff_info['months'],
                'payment_amount': payoff_info['monthly_payment'],
                'total_paid': payoff_info['total_paid']
            })

            # Add this debt's minimum payment to extra for next debt
            if i < len(debts) - 1:  # Not the last debt
                current_extra += debt['minimum_payment']

        return projection

class FinancialHealthCalculator:
    """
    Class to calculate overall financial health score
    """

    def __init__(self, monthly_income, monthly_expenses, total_debt, total_savings, emergency_fund_months=6):
        self.monthly_income = monthly_income
        self.monthly_expenses = monthly_expenses
        self.total_debt = total_debt
        self.total_savings = total_savings
        self.emergency_fund_months = emergency_fund_months

    def calculate_savings_rate(self):
        """Calculate savings rate percentage"""
        if self.monthly_income <= 0:
            return 0
        savings = self.monthly_income - self.monthly_expenses
        return (savings / self.monthly_income) * 100

    def calculate_debt_to_income_ratio(self):
        """Calculate debt-to-income ratio"""
        if self.monthly_income <= 0:
            return float('inf')
        annual_income = self.monthly_income * 12
        return (self.total_debt / annual_income) * 100

    def calculate_emergency_fund_status(self):
        """Calculate emergency fund adequacy"""
        emergency_fund_target = self.monthly_expenses * self.emergency_fund_months
        if emergency_fund_target <= 0:
            return 100 if self.total_savings > 0 else 0
        return min(100, (self.total_savings / emergency_fund_target) * 100)

    def calculate_overall_score(self):
        """
        Calculate overall financial health score (0-100)

        Returns:
            Dictionary with score breakdown
        """
        savings_rate = self.calculate_savings_rate()
        debt_to_income = self.calculate_debt_to_income_ratio()
        emergency_fund_status = self.calculate_emergency_fund_status()

        # Savings rate score (40 points)
        if savings_rate >= 20:
            savings_score = 40
        elif savings_rate >= 10:
            savings_score = 25
        elif savings_rate >= 0:
            savings_score = 10
        else:
            savings_score = 0

        # Debt management score (30 points)
        if debt_to_income == 0:
            debt_score = 30
        elif debt_to_income <= 36:
            debt_score = 30
        elif debt_to_income <= 50:
            debt_score = 20
        else:
            debt_score = 10

        # Emergency fund score (20 points)
        emergency_score = (emergency_fund_status / 100) * 20

        # Consistency bonus (10 points) - simplified for now
        consistency_score = 10

        total_score = savings_score + debt_score + emergency_score + consistency_score

        return {
            'total_score': min(100, total_score),
            'savings_score': savings_score,
            'debt_score': debt_score,
            'emergency_score': emergency_score,
            'consistency_score': consistency_score,
            'savings_rate': round(savings_rate, 2),
            'debt_to_income_ratio': round(debt_to_income, 2),
            'emergency_fund_coverage': round(emergency_fund_status, 2)
        }