"""
Database Models for Budget buds
SQLAlchemy models for the personal finance application
"""

from flask_sqlalchemy import SQLAlchemy
from datetime import datetime, date

db = SQLAlchemy()

class BudgetEntry(db.Model):
    __tablename__ = 'budget_entries'

    id = db.Column(db.Integer, primary_key=True)
    month_year = db.Column(db.Date, nullable=False, unique=True, index=True)
    income = db.Column(db.Float, nullable=False, default=0.0)
    budget_method = db.Column(db.String(50), nullable=False, default='50-30-20 Rule')
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    expenses = db.relationship('Expense', backref='budget_entry', lazy=True,
                              cascade='all, delete-orphan', order_by='Expense.created_at.desc()')

    __table_args__ = (
        db.CheckConstraint('income >= 0', name='check_income_positive'),
        db.CheckConstraint('budget_method IN ("50-30-20 Rule", "60-40 Balanced", "70-30 Rule", "Zero-Based Budget", "Envelope System", "Custom")',
                           name='check_budget_method_valid'),
    )

    def __repr__(self):
        return f'<BudgetEntry {self.month_year.strftime("%Y-%m")}: ₹{self.income}>'

class Expense(db.Model):
    __tablename__ = 'expenses'

    id = db.Column(db.Integer, primary_key=True)
    budget_entry_id = db.Column(db.Integer, db.ForeignKey('budget_entries.id'), nullable=False, index=True)
    category = db.Column(db.String(100), nullable=False, index=True)
    subcategory = db.Column(db.String(100), nullable=False)
    amount = db.Column(db.Float, nullable=False)
    description = db.Column(db.String(255))
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)

    __table_args__ = (
        db.CheckConstraint('amount > 0', name='check_amount_positive'),
        db.CheckConstraint('category IN ("Necessities", "Food", "Entertainment & Leisure", "Others")',
                          name='check_category_valid'),
        db.CheckConstraint('length(subcategory) > 0', name='check_subcategory_not_empty'),
    )

    def __repr__(self):
        return f'<Expense {self.category}/{self.subcategory}: ₹{self.amount}>'



class SavingsGoal(db.Model):
    __tablename__ = 'savings_goals'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False, index=True)
    target_amount = db.Column(db.Float, nullable=False)
    current_amount = db.Column(db.Float, default=0.0)
    target_date = db.Column(db.Date, nullable=True, index=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    __table_args__ = (
        db.CheckConstraint('target_amount > 0', name='check_target_amount_positive'),
        db.CheckConstraint('current_amount >= 0', name='check_current_amount_non_negative'),
        db.CheckConstraint('length(name) > 0', name='check_name_not_empty'),
    )

    def __repr__(self):
        return f'<SavingsGoal {self.name}: ₹{self.current_amount}/₹{self.target_amount}>'

    @property
    def progress_percentage(self):
        """Calculate progress percentage"""
        if self.target_amount == 0:
            return 100.0
        return (self.current_amount / self.target_amount) * 100

    @property
    def is_completed(self):
        """Check if goal is completed"""
        return self.current_amount >= self.target_amount

    @property
    def remaining_amount(self):
        """Calculate remaining amount to reach target"""
        return max(0, self.target_amount - self.current_amount)


class Investment(db.Model):
    """Investment model for tracking personal investments"""

    __tablename__ = 'investments'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False, index=True)
    investment_type = db.Column(db.String(100), nullable=False)  # stocks, mutual_funds, bonds, etc.
    category = db.Column(db.String(100), nullable=False)  # equity, debt, hybrid, etc.

    # Purchase information
    purchase_date = db.Column(db.Date, nullable=False)
    purchase_price = db.Column(db.Float, nullable=False)
    quantity = db.Column(db.Float, nullable=False)
    total_invested = db.Column(db.Float, nullable=False)

    # Current information
    current_price = db.Column(db.Float, nullable=True)
    current_value = db.Column(db.Float, nullable=True)
    last_updated = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Additional details
    broker = db.Column(db.String(100))
    notes = db.Column(db.Text)
    is_active = db.Column(db.Boolean, default=True)

    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    __table_args__ = (
        db.CheckConstraint('purchase_price > 0', name='check_purchase_price_positive'),
        db.CheckConstraint('quantity > 0', name='check_quantity_positive'),
        db.CheckConstraint('total_invested >= 0', name='check_total_invested_non_negative'),
        db.CheckConstraint('length(name) > 0', name='check_name_not_empty'),
    )

    def __repr__(self):
        return f'<Investment {self.name}: ₹{self.total_invested:.2f}>'

    @property
    def current_value_calculated(self):
        """Calculate current value based on quantity and current price"""
        if self.current_price and self.quantity:
            return self.quantity * self.current_price
        return self.current_value or 0

    @property
    def total_return(self):
        """Calculate total return (current value - invested)"""
        current_val = self.current_value_calculated
        return current_val - self.total_invested

    @property
    def total_return_percentage(self):
        """Calculate total return percentage"""
        if self.total_invested > 0:
            return (self.total_return / self.total_invested) * 100
        return 0

    @property
    def is_profit(self):
        """Check if investment is in profit"""
        return self.total_return > 0

    def update_current_price(self, new_price):
        """Update current price and recalculate value"""
        self.current_price = new_price
        self.current_value = self.quantity * new_price
        self.last_updated = datetime.utcnow()
        self.updated_at = datetime.utcnow()


def get_monthly_expenses_summary(month_year=None):
    """Get expenses summary for a specific month"""
    if month_year is None:
        month_year = date.today().replace(day=1)

    budget_entry = BudgetEntry.query.filter_by(month_year=month_year).first()
    if not budget_entry:
        return {}

    expenses = Expense.query.filter_by(budget_entry_id=budget_entry.id).all()

    summary = {}
    for expense in expenses:
        if expense.category not in summary:
            summary[expense.category] = 0
        summary[expense.category] += expense.amount

    return summary

def get_total_savings_for_month(month_year=None):
    """Calculate total savings for a month"""
    if month_year is None:
        month_year = date.today().replace(day=1)

    budget_entry = BudgetEntry.query.filter_by(month_year=month_year).first()
    if not budget_entry:
        return 0

    total_expenses = sum(expense.amount for expense in budget_entry.expenses)
    return budget_entry.income - total_expenses


def get_savings_goals_summary():
    """Get summary of all savings goals"""
    goals = SavingsGoal.query.all()

    total_target = sum(goal.target_amount for goal in goals)
    total_current = sum(goal.current_amount for goal in goals)
    completed_goals = [goal for goal in goals if goal.is_completed]

    return {
        'count': len(goals),
        'total_target': total_target,
        'total_current': total_current,
        'completed_count': len(completed_goals),
        'goals': goals
    }

def get_recent_transactions(limit=10):
    """Get recent transactions across all categories"""
    recent_expenses = Expense.query.order_by(Expense.created_at.desc()).limit(limit).all()

    transactions = []
    for expense in recent_expenses:
        transactions.append({
            'type': 'expense',
            'amount': expense.amount,
            'description': f'{expense.category}: {expense.subcategory}',
            'date': expense.created_at,
            'id': expense.id
        })

    # Sort by date
    transactions.sort(key=lambda x: x['date'], reverse=True)
    return transactions[:limit]

def optimize_database():
    """Perform database optimization tasks"""
    try:
        # Remove orphaned records
        orphaned_expenses = Expense.query.filter(~Expense.budget_entry_id.in_(
            [be.id for be in BudgetEntry.query.all()]
        )).all()

        for expense in orphaned_expenses:
            db.session.delete(expense)

        db.session.commit()
        return True

    except Exception as e:
        db.session.rollback()
        raise e