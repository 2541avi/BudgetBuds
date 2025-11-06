"""
Helper Functions for Budget buds
Utility functions used throughout the application
"""

from datetime import datetime, date
from decimal import Decimal

def calculate_total_expenses(expenses_list):
    """
    Calculate total expenses from a list of expense objects or dictionary

    Args:
        expenses_list: List of expense objects or dictionary of expenses

    Returns:
        Total expense amount as float
    """
    total = 0.0

    if isinstance(expenses_list, dict):
        # Handle dictionary structure
        for category, subcategories in expenses_list.items():
            if isinstance(subcategories, dict):
                total += sum(subcategories.values())
            else:
                total += float(subcategories)
    else:
        # Handle list of expense objects
        for expense in expenses_list:
            if hasattr(expense, 'amount'):
                total += float(expense.amount)
            else:
                # Assume it's a dictionary-like object
                total += float(expense.get('amount', 0))

    return total

def get_savings(income, expenses):
    """
    Calculate savings amount

    Args:
        income: Monthly income
        expenses: Total monthly expenses

    Returns:
        Savings amount (income - expenses)
    """
    return float(income) - float(expenses)

def normalize_to_first_of_month(input_date):
    """
    Normalize a date to the first day of its month

    Args:
        input_date: Date to normalize (string, datetime, or date object)

    Returns:
        Date object for first day of the month
    """
    if isinstance(input_date, str):
        input_date = datetime.strptime(input_date, '%Y-%m-%d').date()
    elif isinstance(input_date, datetime):
        input_date = input_date.date()

    return date(input_date.year, input_date.month, 1)

def format_currency(amount, currency_symbol='₹'):
    """
    Format amount as currency

    Args:
        amount: Numeric amount
        currency_symbol: Currency symbol to use

    Returns:
        Formatted currency string
    """
    try:
        return f"{currency_symbol}{float(amount):,.2f}"
    except (ValueError, TypeError):
        return f"{currency_symbol}0.00"

def calculate_percentage(part, whole):
    """
    Calculate percentage

    Args:
        part: Part value
        whole: Whole value

    Returns:
        Percentage as float
    """
    if whole == 0:
        return 0.0
    return (float(part) / float(whole)) * 100

def get_monthly_date_range(year, month):
    """
    Get the first and last date of a given month

    Args:
        year: Year
        month: Month (1-12)

    Returns:
        Tuple of (first_date, last_date)
    """
    from calendar import monthrange

    first_date = date(year, month, 1)
    last_date = date(year, month, monthrange(year, month)[1])

    return first_date, last_date

def validate_positive_number(value, field_name="value"):
    """
    Validate that a value is a positive number

    Args:
        value: Value to validate
        field_name: Name of the field for error messages

    Returns:
        Validated float value

    Raises:
        ValueError: If validation fails
    """
    try:
        float_value = float(value)
        if float_value < 0:
            raise ValueError(f"{field_name} must be positive")
        return float_value
    except (ValueError, TypeError):
        raise ValueError(f"{field_name} must be a valid number")

def calculate_expense_categories_total(expenses_dict):
    """
    Calculate total for each expense category

    Args:
        expenses_dict: Dictionary of expenses by category

    Returns:
        Dictionary with category totals
    """
    category_totals = {}

    for category, subcategories in expenses_dict.items():
        if isinstance(subcategories, dict):
            category_totals[category] = sum(subcategories.values())
        else:
            category_totals[category] = float(subcategories)

    return category_totals

def get_financial_health_status(savings_rate, debt_to_income_ratio, emergency_fund_coverage):
    """
    Get financial health status based on key metrics

    Args:
        savings_rate: Savings rate percentage
        debt_to_income_ratio: Debt-to-income ratio percentage
        emergency_fund_coverage: Emergency fund coverage percentage

    Returns:
        Status string and description
    """
    if savings_rate >= 20 and debt_to_income_ratio <= 36 and emergency_fund_coverage >= 80:
        return "Excellent", "Your finances are in great shape! Keep up the excellent work."
    elif savings_rate >= 10 and debt_to_income_ratio <= 50 and emergency_fund_coverage >= 50:
        return "Good", "You're doing well financially. Consider small improvements to reach excellent status."
    elif savings_rate >= 0 and debt_to_income_ratio <= 75:
        return "Fair", "Your finances need some attention. Focus on increasing savings and reducing debt."
    else:
        return "Poor", "Your financial situation needs immediate attention. Consider creating a strict budget and seeking financial advice."

def generate_monthly_report(budget_entry, expenses, debts, savings_goals):
    """
    Generate a comprehensive monthly financial report

    Args:
        budget_entry: Budget entry for the month
        expenses: List of expenses for the month
        debts: List of current debts
        savings_goals: List of savings goals

    Returns:
        Dictionary with report data
    """
    total_income = float(budget_entry.income) if budget_entry.income else 0.0
    total_expenses = calculate_total_expenses(expenses)
    total_savings = get_savings(total_income, total_expenses)
    savings_rate = calculate_percentage(total_savings, total_income)

    # Calculate expense breakdown by category
    expense_breakdown = calculate_expense_categories_total(
        {expense.category: expense.amount for expense in expenses}
    )

    # Calculate debt summary
    total_debt = sum(float(debt.remaining_amount) for debt in debts)
    total_debt_payments = sum(float(debt.minimum_payment) for debt in debts)

    # Calculate savings goals progress
    total_goals_target = sum(float(goal.target_amount) for goal in savings_goals)
    total_goals_current = sum(float(goal.current_amount) for goal in savings_goals)
    goals_progress = calculate_percentage(total_goals_current, total_goals_target)

    return {
        'month_year': budget_entry.month_year.strftime('%B %Y'),
        'total_income': total_income,
        'total_expenses': total_expenses,
        'total_savings': total_savings,
        'savings_rate': savings_rate,
        'expense_breakdown': expense_breakdown,
        'total_debt': total_debt,
        'total_debt_payments': total_debt_payments,
        'goals_progress': goals_progress,
        'total_goals_target': total_goals_target,
        'total_goals_current': total_goals_current,
        'budget_method': budget_entry.budget_method
    }

def export_to_csv(data, filename):
    """
    Export data to CSV format (simplified for demo)

    Args:
        data: Data to export
        filename: Output filename

    Returns:
        CSV content as string
    """
    import csv
    import io

    output = io.StringIO()
    writer = csv.writer(output)

    if isinstance(data, dict):
        writer.writerow(['Metric', 'Value'])
        for key, value in data.items():
            writer.writerow([key, value])
    elif isinstance(data, list):
        if data and isinstance(data[0], dict):
            # List of dictionaries
            writer.writerow(data[0].keys())
            for row in data:
                writer.writerow(row.values())

    return output.getvalue()

def calculate_budget_variance(budget_allocation, actual_expenses):
    """
    Calculate variance between budgeted and actual amounts

    Args:
        budget_allocation: Dictionary of budgeted amounts by category
        actual_expenses: Dictionary of actual expenses by category

    Returns:
        Dictionary with variance analysis
    """
    variance = {}

    for category, budgeted in budget_allocation.items():
        actual = actual_expenses.get(category, 0)
        difference = actual - budgeted
        variance_percentage = (difference / budgeted * 100) if budgeted > 0 else 0

        variance[category] = {
            'budgeted': budgeted,
            'actual': actual,
            'difference': difference,
            'variance_percentage': variance_percentage,
            'status': 'under' if difference < 0 else 'over' if difference > 0 else 'on_track'
        }

    return variance