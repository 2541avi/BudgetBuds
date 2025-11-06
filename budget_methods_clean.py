"""
Budget Methods for Budget buds
Business logic for different budgeting strategies
"""

class BudgetMethods:
    """
    Class to handle different budgeting methods and calculations
    """

    def __init__(self, income):
        self.income = income

    def fifty_thirty_twenty(self):
        """
        50-30-20 Rule: 50% necessities, 30% wants, 20% savings
        """
        return {
            'Necessities': self.income * 0.50,
            'Wants': self.income * 0.30,
            'Savings': self.income * 0.20
        }

    def seventy_twenty_ten(self):
        """
        70-20-10 Rule: 70% necessities, 20% savings, 10% leisure/debt repayment
        """
        return {
            'Necessities': self.income * 0.70,
            'Savings': self.income * 0.20,
            'Leisure/Debt': self.income * 0.10
        }

    def zero_based(self, actual_expenses):
        """
        Zero-based budgeting: Assign every rupee to a category

        Args:
            actual_expenses: Dictionary of actual expenses by category

        Returns:
            Dictionary with allocated budget per category
        """
        allocation = {}
        total_allocated = 0

        # Allocate actual expenses
        for category, amount in actual_expenses.items():
            allocation[category] = amount
            total_allocated += amount

        # Calculate remaining amount
        remaining = self.income - total_allocated

        if remaining > 0:
            allocation['Unallocated'] = remaining

        return allocation

    def get_budget_breakdown(self, method, actual_expenses=None):
        """
        Get budget breakdown for a specific method

        Args:
            method: Budget method name
            actual_expenses: Dictionary of actual expenses (for zero-based)

        Returns:
            Dictionary with budget allocation
        """
        if method == "50-30-20 Rule":
            return self.fifty_thirty_twenty()
        elif method == "70-20-10 Rule":
            return self.seventy_twenty_ten()
        elif method == "Zero-Based Budgeting":
            if actual_expenses:
                return self.zero_based(actual_expenses)
            else:
                return {}
        else:
            return {}

    def calculate_variance(self, budget_allocation, actual_expenses):
        """
        Calculate variance between budget and actual expenses

        Args:
            budget_allocation: Budgeted amounts by category
            actual_expenses: Actual expenses by category

        Returns:
            Dictionary with variance analysis
        """
        variance = {}

        for category, budgeted_amount in budget_allocation.items():
            actual_amount = actual_expenses.get(category, 0)
            difference = actual_amount - budgeted_amount
            variance[category] = {
                'budgeted': budgeted_amount,
                'actual': actual_amount,
                'difference': difference,
                'variance_percentage': (difference / budgeted_amount * 100) if budgeted_amount > 0 else 0
            }

        return variance