"""
Database Models for Budget buds
SQLAlchemy models for the personal finance application
"""

from flask_sqlalchemy import SQLAlchemy
from datetime import datetime, date

db = SQLAlchemy()

class BudgetEntry(db.Model):
    """Model for monthly budget entries"""
    __tablename__ = 'budget_entries'

    id = db.Column(db.Integer, primary_key=True)
    month_year = db.Column(db.Date, nullable=False, unique=True)
    income = db.Column(db.Float, default=0.0)
    budget_method = db.Column(db.String(50), default='50-30-20 Rule')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationship with expenses
    expenses = db.relationship('Expense', backref='budget_entry', lazy=True, cascade='all, delete-orphan')

    def __repr__(self):
        return f'<BudgetEntry {self.month_year} - ₹{self.income}>'

class Expense(db.Model):
    """Model for expense items"""
    __tablename__ = 'expenses'

    id = db.Column(db.Integer, primary_key=True)
    budget_entry_id = db.Column(db.Integer, db.ForeignKey('budget_entries.id'), nullable=False)
    category = db.Column(db.String(100), nullable=False)
    subcategory = db.Column(db.String(100), nullable=False)
    amount = db.Column(db.Float, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f'<Expense {self.category}/{self.subcategory} - ₹{self.amount}>'

class Debt(db.Model):
    """Model for debt tracking"""
    __tablename__ = 'debts'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    total_amount = db.Column(db.Float, nullable=False)
    remaining_amount = db.Column(db.Float, nullable=False)
    interest_rate = db.Column(db.Float, default=0.0)
    minimum_payment = db.Column(db.Float, default=0.0)
    due_day = db.Column(db.Integer, default=1)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationship with payments
    payments = db.relationship('DebtPayment', backref='debt', lazy=True, cascade='all, delete-orphan')

    def __repr__(self):
        return f'<Debt {self.name} - ₹{self.remaining_amount} remaining>'

class DebtPayment(db.Model):
    """Model for debt payment records"""
    __tablename__ = 'debt_payments'

    id = db.Column(db.Integer, primary_key=True)
    debt_id = db.Column(db.Integer, db.ForeignKey('debts.id'), nullable=False)
    amount = db.Column(db.Float, nullable=False)
    payment_date = db.Column(db.Date, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f'<DebtPayment ₹{self.amount} on {self.payment_date}>'

class SavingsGoal(db.Model):
    """Model for savings goals"""
    __tablename__ = 'savings_goals'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    target_amount = db.Column(db.Float, nullable=False)
    current_amount = db.Column(db.Float, default=0.0)
    target_date = db.Column(db.Date, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def __repr__(self):
        return f'<SavingsGoal {self.name} - ₹{self.current_amount}/₹{self.target_amount}>'

    @property
    def progress_percentage(self):
        """Calculate progress percentage"""
        if self.target_amount > 0:
            return (self.current_amount / self.target_amount) * 100
        return 0.0

# Database helper functions
def init_database():
    """Initialize the database"""
    try:
        db.create_all()
        print("✅ Database initialized successfully")
        return True
    except Exception as e:
        print(f"❌ Database initialization failed: {e}")
        return False

def normalize_to_first_of_month(input_date):
    """Normalize a date to the first day of its month"""
    if isinstance(input_date, str):
        input_date = datetime.strptime(input_date, '%Y-%m-%d').date()
    elif isinstance(input_date, datetime):
        input_date = input_date.date()
    return date(input_date.year, input_date.month, 1)

def get_or_create_budget_entry(month_year):
    """Get or create a budget entry for a specific month"""
    month_year = normalize_to_first_of_month(month_year)

    entry = BudgetEntry.query.filter_by(month_year=month_year).first()

    if not entry:
        entry = BudgetEntry(
            month_year=month_year,
            income=0.0,
            budget_method='50-30-20 Rule'
        )
        db.session.add(entry)
        db.session.commit()

    return entry

def update_budget_entry(month_year, income=None, budget_method=None):
    """Update budget entry for a specific month"""
    month_year = normalize_to_first_of_month(month_year)

    entry = BudgetEntry.query.filter_by(month_year=month_year).first()

    if not entry:
        entry = BudgetEntry(month_year=month_year)
        db.session.add(entry)

    if income is not None:
        entry.income = income

    if budget_method is not None:
        entry.budget_method = budget_method

    entry.updated_at = datetime.utcnow()
    db.session.commit()

    return True

def save_expenses(budget_entry_id, expenses_dict):
    """Save expenses for a budget entry"""
    # Delete existing expenses for this entry
    Expense.query.filter_by(budget_entry_id=budget_entry_id).delete()

    # Add new expenses
    for category, subcategories in expenses_dict.items():
        for subcategory, amount in subcategories.items():
            if amount > 0:
                expense = Expense(
                    budget_entry_id=budget_entry_id,
                    category=category,
                    subcategory=subcategory,
                    amount=amount
                )
                db.session.add(expense)

    db.session.commit()
    return True

def get_expenses(budget_entry_id):
    """Get expenses for a budget entry"""
    expenses = Expense.query.filter_by(budget_entry_id=budget_entry_id).all()

    # Convert to nested dictionary structure
    expenses_dict = {
        'Necessities': {'Rent': 0.0, 'EMI/Loans': 0.0, 'Utilities': 0.0},
        'Food': {'Groceries': 0.0, 'Dining': 0.0},
        'Entertainment & Leisure': {'Entertainment': 0.0},
        'Others': {'Other': 0.0}
    }

    for expense in expenses:
        if expense.category in expenses_dict and expense.subcategory in expenses_dict[expense.category]:
            expenses_dict[expense.category][expense.subcategory] = float(expense.amount)

    return expenses_dict

def get_all_budget_entries():
    """Get all budget entries ordered by month"""
    return BudgetEntry.query.order_by(BudgetEntry.month_year.desc()).all()

def add_debt(name, total_amount, interest_rate=0, minimum_payment=0, due_day=1):
    """Add a new debt"""
    debt = Debt(
        name=name,
        total_amount=total_amount,
        remaining_amount=total_amount,  # Initially same as total
        interest_rate=interest_rate,
        minimum_payment=minimum_payment,
        due_day=due_day
    )

    db.session.add(debt)
    db.session.commit()

    return debt

def get_all_debts():
    """Get all debts"""
    return Debt.query.order_by(Debt.created_at.desc()).all()

def update_debt(debt_id, remaining_amount):
    """Update debt remaining amount"""
    debt = Debt.query.get(debt_id)

    if not debt:
        raise ValueError(f"Debt with id {debt_id} not found")

    if remaining_amount > debt.total_amount:
        raise ValueError(f"Remaining amount ({remaining_amount}) cannot exceed total amount ({debt.total_amount})")

    debt.remaining_amount = remaining_amount
    debt.updated_at = datetime.utcnow()
    db.session.commit()

def delete_debt(debt_id):
    """Delete a debt"""
    debt = Debt.query.get(debt_id)
    if debt:
        db.session.delete(debt)
        db.session.commit()

def add_debt_payment(debt_id, amount, payment_date):
    """Record a debt payment"""
    debt = Debt.query.get(debt_id)

    if not debt:
        raise ValueError(f"Debt with id {debt_id} not found")

    # Ensure payment doesn't exceed remaining amount
    if amount > debt.remaining_amount:
        amount = debt.remaining_amount

    # Add payment record
    payment = DebtPayment(
        debt_id=debt_id,
        amount=amount,
        payment_date=payment_date
    )
    db.session.add(payment)

    # Update debt remaining amount (capped at 0)
    debt.remaining_amount = max(0, debt.remaining_amount - amount)
    debt.updated_at = datetime.utcnow()
    db.session.commit()

    return amount

def get_debt_payments(debt_id):
    """Get all payments for a debt"""
    return DebtPayment.query.filter_by(debt_id=debt_id).order_by(DebtPayment.payment_date.desc()).all()

def add_savings_goal(name, target_amount, current_amount=0, target_date=None):
    """Add a new savings goal"""
    goal = SavingsGoal(
        name=name,
        target_amount=target_amount,
        current_amount=current_amount,
        target_date=target_date
    )

    db.session.add(goal)
    db.session.commit()

    return goal

def get_all_savings_goals():
    """Get all savings goals"""
    return SavingsGoal.query.order_by(SavingsGoal.created_at.desc()).all()

def update_savings_goal(goal_id, current_amount=None, target_amount=None, target_date=None):
    """Update a savings goal"""
    goal = SavingsGoal.query.get(goal_id)

    if not goal:
        raise ValueError(f"Savings goal with id {goal_id} not found")

    if current_amount is not None:
        goal.current_amount = current_amount

    if target_amount is not None:
        goal.target_amount = target_amount

    if target_date is not None:
        goal.target_date = target_date

    goal.updated_at = datetime.utcnow()
    db.session.commit()

def delete_savings_goal(goal_id):
    """Delete a savings goal"""
    goal = SavingsGoal.query.get(goal_id)
    if goal:
        db.session.delete(goal)
        db.session.commit()