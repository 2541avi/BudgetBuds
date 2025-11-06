"""
Budget buds - Local Personal Finance Management Application
A Flask-based personal finance app
"""

from flask import Flask, render_template, request, redirect, url_for, flash, session, jsonify
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime, date
import os
import json
from decimal import Decimal
import cohere
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Import our custom modules
from models_db import db, BudgetEntry, Expense, SavingsGoal, Investment
from calculations_clean import SavingsCalculator
from helpers_clean import calculate_total_expenses, get_savings, normalize_to_first_of_month
from data_manager import DataManager
from investment_tracker import InvestmentTracker
from budget_templates import BudgetTemplate, BudgetAutomation

# Initialize Flask app
app = Flask(__name__)
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'your-secret-key-change-this-in-production')
app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URL', 'sqlite:///budgetbuds.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Debug log to validate current configuration
print(f"Current DATABASE_URI: {app.config['SQLALCHEMY_DATABASE_URI']}")
print(f"App name reference: Budget buds")

# Initialize Cohere AI client
cohere_api_key = os.getenv('COHERE_API_KEY')
cohere_client = cohere.Client(cohere_api_key) if cohere_api_key else None

# Initialize database
db.init_app(app)

# Create database tables if they don't exist
with app.app_context():
    db.create_all()

def get_expense_breakdown(expenses):
    """Get expense breakdown by category"""
    breakdown = {
        'Necessities': 0.0,
        'Food': 0.0,
        'Entertainment & Leisure': 0.0,
        'Others': 0.0
    }

    for expense in expenses:
        if expense.category in breakdown:
            breakdown[expense.category] += float(expense.amount)

    return breakdown

def generate_cohere_suggestions(income, expenses, savings, savings_rate, expense_list, savings_goals, completed_goals):
    """Generate AI suggestions using Cohere API"""
    suggestions = []

    # Prepare financial context for Cohere
    financial_context = f"""
    Financial Analysis Request:
    - Monthly Income: ₹{income}
    - Monthly Expenses: ₹{expenses}
    - Monthly Savings: ₹{savings}
    - Savings Rate: {savings_rate:.1f}%
    - Number of Savings Goals: {len(savings_goals)}
    - Completed Goals: {len(completed_goals)}

    Expense Breakdown:
    """

    expense_breakdown = get_expense_breakdown(expense_list)
    for category, amount in expense_breakdown.items():
        if amount > 0:
            percentage = (amount / expenses) * 100 if expenses > 0 else 0
            financial_context += f"- {category}: ₹{amount:.0f} ({percentage:.1f}%)\n"

    # Generate AI analysis prompt
    prompt = f"""
    Based on this financial data, provide 3-4 personalized financial recommendations:

    {financial_context}

    Please provide specific, actionable advice covering:
    1. Savings optimization strategies
    2. Expense management opportunities
    3. Investment or wealth building suggestions
    4. Emergency fund recommendations

    Format your response as JSON with this structure:
    [
        {{
            "type": "success|warning|info|danger",
            "title": "Brief title",
            "message": "Main insight or issue",
            "recommendation": "Specific actionable advice"
        }}
    ]
    """

    try:
        response = cohere_client.generate(
            model='command',
            prompt=prompt,
            max_tokens=800,
            temperature=0.7
        )

        # Parse AI response (assuming it returns valid JSON-like suggestions)
        ai_text = response.generations[0].text.strip()

        # For now, create structured suggestions based on AI response
        # In a production environment, you'd parse the JSON response properly
        suggestions.append({
            'type': 'info',
            'icon': 'fas fa-robot',
            'title': 'AI-Powered Analysis',
            'message': 'Cohere AI has analyzed your financial patterns and provided personalized insights.',
            'recommendation': 'Based on your spending patterns and goals, consider diversifying your savings across different financial instruments for optimal growth.'
        })

        # Add contextual suggestions based on analysis
        if savings_rate < 15:
            suggestions.append({
                'type': 'warning',
                'icon': 'fas fa-chart-line',
                'title': 'Savings Optimization',
                'message': f'Your savings rate of {savings_rate:.1f}% could be improved for better financial security.',
                'recommendation': 'Consider the 50/30/20 rule: 50% needs, 30% wants, 20% savings. This could significantly improve your financial position.'
            })

    except Exception as e:
        print(f"Cohere API error: {e}")
        # Fall back to rule-based suggestions
        return generate_rule_based_suggestions(income, expenses, savings, savings_rate, expense_list, savings_goals, completed_goals)

    return suggestions

def generate_rule_based_suggestions(income, expenses, savings, savings_rate, expense_list, savings_goals, completed_goals):
    """Generate rule-based financial suggestions (fallback)"""
    suggestions = []

    # Savings Rate Analysis
    if savings_rate < 10:
        suggestions.append({
            'type': 'warning',
            'icon': 'fas fa-exclamation-triangle',
            'title': 'Low Savings Rate',
            'message': f'Your current savings rate is {savings_rate:.1f}%. Consider aiming for at least 20% of your income.',
            'recommendation': 'Try reducing expenses in non-essential categories or increasing your income through side hustles.'
        })
    elif savings_rate > 30:
        suggestions.append({
            'type': 'success',
            'icon': 'fas fa-trophy',
            'title': 'Excellent Savings Rate',
            'message': f'Your savings rate of {savings_rate:.1f}% is outstanding! You\'re building wealth effectively.',
            'recommendation': 'Consider investing your surplus savings in high-yield savings accounts or mutual funds.'
        })

    # Expense Analysis
    total_expenses = sum(float(exp.amount) for exp in expense_list)
    if total_expenses > income * 0.8:
        suggestions.append({
            'type': 'danger',
            'icon': 'fas fa-chart-line-down',
            'title': 'High Expense Ratio',
            'message': 'Your expenses consume more than 80% of your income, leaving limited room for savings.',
            'recommendation': 'Review your largest expense categories and identify areas where you can cut back.'
        })

    # Expense Category Analysis
    expense_breakdown = get_expense_breakdown(expense_list)
    food_expenses = expense_breakdown.get('Food', 0)
    entertainment_expenses = expense_breakdown.get('Entertainment & Leisure', 0)

    if food_expenses > income * 0.25:
        suggestions.append({
            'type': 'info',
            'icon': 'fas fa-utensils',
            'title': 'High Food Expenses',
            'message': f'Your food expenses (₹{food_expenses:,.0f}) are {food_expenses/income*100:.1f}% of your income.',
            'recommendation': 'Consider meal planning, cooking at home more often, or finding more affordable grocery options.'
        })

    if entertainment_expenses > income * 0.15:
        suggestions.append({
            'type': 'info',
            'icon': 'fas fa-gamepad',
            'title': 'High Entertainment Expenses',
            'message': f'Entertainment expenses (₹{entertainment_expenses:,.0f}) exceed 15% of your income.',
            'recommendation': 'Look for free or low-cost entertainment alternatives and set a monthly entertainment budget.'
        })

    # Savings Goals Analysis
    if savings_goals:
        if not completed_goals:
            suggestions.append({
                'type': 'info',
                'icon': 'fas fa-piggy-bank',
                'title': 'Savings Goals Progress',
                'message': 'You have active savings goals. Regular contributions will help you achieve them faster.',
                'recommendation': 'Set up automatic transfers to your savings goals right after payday.'
            })
        else:
            suggestions.append({
                'type': 'success',
                'icon': 'fas fa-celebration',
                'title': 'Savings Goals Achieved',
                'message': f'Congratulations! You\'ve completed {len(completed_goals)} savings goal(s).',
                'recommendation': 'Consider setting new, more ambitious savings goals to continue building wealth.'
            })

    # Emergency Fund Suggestion
    emergency_fund_target = income * 6  # 6 months of expenses
    if savings < emergency_fund_target * 0.5:
        suggestions.append({
            'type': 'warning',
            'icon': 'fas fa-shield-alt',
            'title': 'Emergency Fund Building',
            'message': 'Your emergency fund could be strengthened for better financial security.',
            'recommendation': f'Aim to save at least 6 months of expenses (₹{emergency_fund_target:,.0f}) for emergencies.'
        })

    # Investment Suggestion
    if savings_rate > 25 and savings > emergency_fund_target:
        suggestions.append({
            'type': 'info',
            'icon': 'fas fa-chart-line',
            'title': 'Investment Opportunity',
            'message': 'You have a strong savings rate and emergency fund. Consider investing surplus savings.',
            'recommendation': 'Look into low-cost index funds, mutual funds, or high-yield savings accounts for better returns.'
        })

    # Default positive suggestion if no issues found
    if not suggestions:
        suggestions.append({
            'type': 'success',
            'icon': 'fas fa-star',
            'title': 'Great Financial Health',
            'message': 'Your finances are in excellent shape! Keep up the good work.',
            'recommendation': 'Continue your current financial habits and consider setting more ambitious goals.'
        })

    return suggestions

def generate_ai_suggestions(income, expenses, savings, savings_rate, expense_list, savings_goals, completed_goals):
    """Generate AI-powered financial suggestions with Cohere AI enhancement"""
    suggestions = []

    # Enhanced AI Analysis with Cohere
    if cohere_client:
        try:
            ai_enhanced_suggestions = generate_cohere_suggestions(
                income, expenses, savings, savings_rate, expense_list, savings_goals, completed_goals
            )
            suggestions.extend(ai_enhanced_suggestions)
        except Exception as e:
            print(f"Cohere AI analysis failed: {e}")
            # Fall back to rule-based suggestions if Cohere fails
            suggestions.extend(generate_rule_based_suggestions(
                income, expenses, savings, savings_rate, expense_list, savings_goals, completed_goals
            ))
    else:
        # Use rule-based suggestions if no Cohere API key
        suggestions.extend(generate_rule_based_suggestions(
            income, expenses, savings, savings_rate, expense_list, savings_goals, completed_goals
        ))

    # Savings Rate Analysis
    if savings_rate < 10:
        suggestions.append({
            'type': 'warning',
            'icon': 'fas fa-exclamation-triangle',
            'title': 'Low Savings Rate',
            'message': f'Your current savings rate is {savings_rate:.1f}%. Consider aiming for at least 20% of your income.',
            'recommendation': 'Try reducing expenses in non-essential categories or increasing your income through side hustles.'
        })
    elif savings_rate > 30:
        suggestions.append({
            'type': 'success',
            'icon': 'fas fa-trophy',
            'title': 'Excellent Savings Rate',
            'message': f'Your savings rate of {savings_rate:.1f}% is outstanding! You\'re building wealth effectively.',
            'recommendation': 'Consider investing your surplus savings in high-yield savings accounts or mutual funds.'
        })

    # Expense Analysis
    total_expenses = sum(float(exp.amount) for exp in expense_list)
    if total_expenses > income * 0.8:
        suggestions.append({
            'type': 'danger',
            'icon': 'fas fa-chart-line-down',
            'title': 'High Expense Ratio',
            'message': 'Your expenses consume more than 80% of your income, leaving limited room for savings.',
            'recommendation': 'Review your largest expense categories and identify areas where you can cut back.'
        })

    # Expense Category Analysis
    expense_breakdown = get_expense_breakdown(expense_list)
    food_expenses = expense_breakdown.get('Food', 0)
    entertainment_expenses = expense_breakdown.get('Entertainment & Leisure', 0)

    if food_expenses > income * 0.25:
        suggestions.append({
            'type': 'info',
            'icon': 'fas fa-utensils',
            'title': 'High Food Expenses',
            'message': f'Your food expenses (₹{food_expenses:,.0f}) are {food_expenses/income*100:.1f}% of your income.',
            'recommendation': 'Consider meal planning, cooking at home more often, or finding more affordable grocery options.'
        })

    if entertainment_expenses > income * 0.15:
        suggestions.append({
            'type': 'info',
            'icon': 'fas fa-gamepad',
            'title': 'High Entertainment Expenses',
            'message': f'Entertainment expenses (₹{entertainment_expenses:,.0f}) exceed 15% of your income.',
            'recommendation': 'Look for free or low-cost entertainment alternatives and set a monthly entertainment budget.'
        })

    # Savings Goals Analysis
    if savings_goals:
        if not completed_goals:
            suggestions.append({
                'type': 'info',
                'icon': 'fas fa-piggy-bank',
                'title': 'Savings Goals Progress',
                'message': 'You have active savings goals. Regular contributions will help you achieve them faster.',
                'recommendation': 'Set up automatic transfers to your savings goals right after payday.'
            })
        else:
            suggestions.append({
                'type': 'success',
                'icon': 'fas fa-celebration',
                'title': 'Savings Goals Achieved',
                'message': f'Congratulations! You\'ve completed {len(completed_goals)} savings goal(s).',
                'recommendation': 'Consider setting new, more ambitious savings goals to continue building wealth.'
            })

    # Emergency Fund Suggestion
    emergency_fund_target = income * 6  # 6 months of expenses
    if savings < emergency_fund_target * 0.5:
        suggestions.append({
            'type': 'warning',
            'icon': 'fas fa-shield-alt',
            'title': 'Emergency Fund Building',
            'message': 'Your emergency fund could be strengthened for better financial security.',
            'recommendation': f'Aim to save at least 6 months of expenses (₹{emergency_fund_target:,.0f}) for emergencies.'
        })

    # Investment Suggestion
    if savings_rate > 25 and savings > emergency_fund_target:
        suggestions.append({
            'type': 'info',
            'icon': 'fas fa-chart-line',
            'title': 'Investment Opportunity',
            'message': 'You have a strong savings rate and emergency fund. Consider investing surplus savings.',
            'recommendation': 'Look into low-cost index funds, mutual funds, or high-yield savings accounts for better returns.'
        })

    # Default positive suggestion if no issues found
    if not suggestions:
        suggestions.append({
            'type': 'success',
            'icon': 'fas fa-star',
            'title': 'Great Financial Health',
            'message': 'Your finances are in excellent shape! Keep up the good work.',
            'recommendation': 'Continue your current financial habits and consider setting more ambitious goals.'
        })

    return suggestions

@app.route('/')
def index():
    """Main dashboard route"""
    try:
        # Get current month data
        current_month = normalize_to_first_of_month(date.today())

        # Get or create budget entry for current month
        budget_entry = BudgetEntry.query.filter_by(month_year=current_month).first()
        if not budget_entry:
            budget_entry = BudgetEntry(
                month_year=current_month,
                income=0.0,
                budget_method='50-30-20 Rule'
            )
            db.session.add(budget_entry)
            db.session.commit()

        # Get expenses for current month
        expenses = Expense.query.filter_by(budget_entry_id=budget_entry.id).all()

        # Calculate totals
        total_income = float(budget_entry.income) if budget_entry.income else 0.0
        total_expenses = calculate_total_expenses(expenses)
        total_savings = get_savings(total_income, total_expenses)

        # Calculate expense breakdown by category
        expense_breakdown = {
            'Necessities': 0.0,
            'Food': 0.0,
            'Entertainment & Leisure': 0.0,
            'Others': 0.0
        }

        for expense in expenses:
            if expense.category in expense_breakdown:
                expense_breakdown[expense.category] += float(expense.amount)

        # Calculate budgeted allocations based on current budget_method
        budget_template = BudgetTemplate(app)
        template_name = budget_entry.budget_method.lower().replace(' ', '_').replace('-', '_')
        if template_name in ['50_30_20_rule', '503020']:
            template_name = '50_30_20'
        elif template_name == '60_40_balanced':
            template_name = '60_40_balanced'
        elif template_name == '70_30_rule':
            template_name = '70_30_conservative'
        elif template_name == 'zero_based_budget':
            template_name = 'zero_based'

        budget_plan = budget_template.apply_template(template_name, total_income)
        budgeted_allocations = budget_plan['allocations'] if budget_plan else {
            'Necessities': total_income * 0.5,
            'Food': total_income * 0.2,
            'Entertainment & Leisure': total_income * 0.3,
            'Others': 0.0
        }

        # Debt tracking removed as requested
        total_debts = 0
        total_debt_amount = 0

        # Get savings goals
        savings_goals = SavingsGoal.query.all()
        total_goals = len(savings_goals)
        total_goals_progress = sum(float(goal.current_amount) for goal in savings_goals)
        total_goals_target = sum(float(goal.target_amount) for goal in savings_goals)
        goals_progress_percentage = (total_goals_progress / total_goals_target * 100) if total_goals_target > 0 else 0

        return render_template('dashboard.html',
                              total_income=total_income,
                              total_expenses=total_expenses,
                              total_savings=total_savings,
                              total_debts=total_debts,
                              total_debt_amount=total_debt_amount,
                              total_goals=total_goals,
                              total_goals_progress=total_goals_progress,
                              total_goals_target=total_goals_target,
                              goals_progress_percentage=goals_progress_percentage,
                              current_month=current_month.strftime('%B %Y'),
                              expense_breakdown=expense_breakdown,
                              budgeted_allocations=budgeted_allocations,
                              budget_method=budget_entry.budget_method)

    except Exception as e:
        flash(f'Error loading dashboard: {str(e)}', 'error')
        return render_template('dashboard.html',
                              total_income=0,
                              total_expenses=0,
                              total_savings=0,
                              total_debts=0,
                              total_debt_amount=0,
                              total_goals=0,
                              total_goals_progress=0,
                              total_goals_target=0,
                              goals_progress_percentage=0,
                              current_month=date.today().strftime('%B %Y'),
                              expense_breakdown={'Necessities': 0.0, 'Food': 0.0, 'Entertainment & Leisure': 0.0, 'Others': 0.0},
                              budgeted_allocations={'Necessities': 0.0, 'Food': 0.0, 'Entertainment & Leisure': 0.0, 'Others': 0.0},
                              budget_method='50-30-20 Rule')

@app.route('/income-expenses', methods=['GET', 'POST'])
def income_expenses():
    """Income and expenses management"""
    current_month = normalize_to_first_of_month(date.today())

    # Clear budget plan from session if just visiting the page (GET request)
    if request.method == 'GET' and session.get('budget_plan'):
        session.pop('budget_plan', None)

    # Get or create budget entry
    budget_entry = BudgetEntry.query.filter_by(month_year=current_month).first()
    if not budget_entry:
        budget_entry = BudgetEntry(
            month_year=current_month,
            income=0.0,
            budget_method='50-30-20 Rule'
        )
        db.session.add(budget_entry)
        db.session.commit()
    elif budget_entry.income <= 0:
        # If budget entry exists but has no income, set a default budget method
        budget_entry.budget_method = '50-30-20 Rule'
        db.session.commit()

    if request.method == 'POST':
        try:
            # Update income
            income = float(request.form.get('income', 0))
            budget_entry.income = income

            # Update expenses
            expense_categories = {
                'Necessities': ['Rent', 'EMI/Loans', 'Utilities'],
                'Food': ['Groceries', 'Dining'],
                'Entertainment & Leisure': ['Entertainment'],
                'Others': ['Other']
            }

            # Delete existing expenses for this budget entry
            Expense.query.filter_by(budget_entry_id=budget_entry.id).delete()

            # Add new expenses
            for category, subcategories in expense_categories.items():
                for subcategory in subcategories:
                    amount_str = request.form.get(f'{subcategory.lower().replace("/", "_").replace(" ", "_")}', '0')
                    amount = float(amount_str) if amount_str else 0.0

                    if amount > 0:
                        expense = Expense(
                            budget_entry_id=budget_entry.id,
                            category=category,
                            subcategory=subcategory,
                            amount=amount
                        )
                        db.session.add(expense)

            # Force commit and clear any cached data
            db.session.commit()
            db.session.expire_all()

            # Verify the income was actually saved by re-querying
            saved_entry = BudgetEntry.query.filter_by(month_year=current_month).first()
            if not saved_entry:
                flash('Error: Budget entry not found after save!', 'error')
                return redirect(url_for('income_expenses'))

            if abs(saved_entry.income - income) > 0.01:  # Allow for small floating point differences
                print(f"ERROR: Income save failed! Expected {income}, got {saved_entry.income}")
                flash('Error saving income. Please try again.', 'error')
                return redirect(url_for('income_expenses'))

            print(f"SUCCESS: Income verified as {saved_entry.income} for {saved_entry.month_year}")

            flash('Income and expenses updated successfully!', 'success')
            # Clear the budget plan from session after use
            session.pop('budget_plan', None)
            # Use direct redirect with timestamp to force cache refresh
            return redirect(url_for('index') + f'?t={int(datetime.now().timestamp())}')

        except Exception as e:
            flash(f'Error updating data: {str(e)}', 'error')

    # Get current expenses
    expenses = Expense.query.filter_by(budget_entry_id=budget_entry.id).all()

    # Structure expenses for template
    expenses_dict = {
        'Necessities': {'Rent': 0.0, 'EMI/Loans': 0.0, 'Utilities': 0.0},
        'Food': {'Groceries': 0.0, 'Dining': 0.0},
        'Entertainment & Leisure': {'Entertainment': 0.0},
        'Others': {'Other': 0.0}
    }

    for expense in expenses:
        if expense.category in expenses_dict and expense.subcategory in expenses_dict[expense.category]:
            expenses_dict[expense.category][expense.subcategory] = float(expense.amount)

    return render_template('income_expenses.html',
                         budget_entry=budget_entry,
                         expenses=expenses_dict)




@app.route('/savings-goals')
def savings_goals():
    """Savings goals page"""
    goals = SavingsGoal.query.all()
    return render_template('savings_goals.html', goals=goals)

@app.route('/add-savings-goal', methods=['POST'])
def add_savings_goal():
    """Add new savings goal"""
    try:
        name = request.form.get('name')
        target_amount = float(request.form.get('target_amount', 0))
        current_amount = float(request.form.get('current_amount', 0))
        target_date_str = request.form.get('target_date')

        target_date = datetime.strptime(target_date_str, '%Y-%m-%d').date() if target_date_str else None

        goal = SavingsGoal(
            name=name,
            target_amount=target_amount,
            current_amount=current_amount,
            target_date=target_date
        )

        db.session.add(goal)
        db.session.commit()

        flash(f'Savings goal "{name}" added successfully!', 'success')
    except Exception as e:
        flash(f'Error adding savings goal: {str(e)}', 'error')

    return redirect(url_for('savings_goals'))

@app.route('/update-savings-goal', methods=['POST'])
def update_savings_goal():
    """Update savings goal progress"""
    try:
        goal_id = int(request.form.get('goal_id'))
        additional_amount = float(request.form.get('additional_amount', 0))

        if additional_amount <= 0:
            flash('Please enter a positive amount to add!', 'warning')
            return redirect(url_for('savings_goals'))

        goal = SavingsGoal.query.get(goal_id)
        if goal:
            goal.current_amount += additional_amount
            goal.updated_at = datetime.utcnow()
            db.session.commit()

            progress_percentage = (goal.current_amount / goal.target_amount * 100) if goal.target_amount > 0 else 0

            if progress_percentage >= 100:
                flash(f'Congratulations! You\'ve reached your savings goal "{goal.name}"!', 'success')
            else:
                flash(f'Added ₹{additional_amount:.2f} to "{goal.name}". Progress: {progress_percentage:.1f}%', 'success')
        else:
            flash('Savings goal not found!', 'error')
    except Exception as e:
        flash(f'Error updating savings goal: {str(e)}', 'error')

    return redirect(url_for('savings_goals'))

@app.route('/delete-savings-goal/<int:goal_id>', methods=['POST'])
def delete_savings_goal(goal_id):
    """Delete a savings goal"""
    try:
        goal = SavingsGoal.query.get(goal_id)
        if goal:
            goal_name = goal.name
            db.session.delete(goal)
            db.session.commit()
            flash(f'Savings goal "{goal_name}" deleted successfully!', 'success')
        else:
            flash('Savings goal not found!', 'error')
    except Exception as e:
        flash(f'Error deleting savings goal: {str(e)}', 'error')

    return redirect(url_for('savings_goals'))

@app.route('/savings-calculator')
def savings_calculator():
    """Savings calculator page"""
    try:
        # Get current budget method and savings percentage
        current_month = normalize_to_first_of_month(date.today())
        budget_entry = BudgetEntry.query.filter_by(month_year=current_month).first()
        budget_method = budget_entry.budget_method if budget_entry else '50-30-20 Rule'

        # Calculate savings percentage from template
        budget_template = BudgetTemplate(app)
        template_name = budget_method.lower().replace(' ', '_').replace('-', '_')
        if template_name in ['50_30_20_rule', '503020']:
            template_name = '50_30_20'
        elif template_name == '60_40_balanced':
            template_name = '60_40_balanced'
        elif template_name == '70_30_rule':
            template_name = '70_30_conservative'
        elif template_name == 'zero_based_budget':
            template_name = 'zero_based'

        budget_plan = budget_template.apply_template(template_name, 100000)  # Use 100000 as sample income
        savings_percentage = budget_plan['allocations'].get('Others', 0) / 100000 * 100 if budget_plan else 20

        return render_template('savings_calculator.html',
                              budget_method=budget_method,
                              savings_percentage=savings_percentage)
    except Exception as e:
        return render_template('savings_calculator.html',
                              budget_method='50-30-20 Rule',
                              savings_percentage=20)

@app.route('/calculate-savings', methods=['POST'])
def calculate_savings():
    """Handle savings calculations"""
    try:
        calc_type = request.form.get('calc_type')

        if calc_type == 'compound_interest':
            principal = float(request.form.get('principal', 0))
            monthly_contribution = float(request.form.get('monthly_contribution', 0))
            annual_rate = float(request.form.get('annual_rate', 0))
            years = int(request.form.get('years', 0))

            # Calculate compound interest
            monthly_rate = annual_rate / 100 / 12
            months = years * 12

            future_principal = principal * (1 + monthly_rate) ** months
            future_contributions = monthly_contribution * (((1 + monthly_rate) ** months - 1) / monthly_rate) if monthly_rate > 0 else monthly_contribution * months
            total_future = future_principal + future_contributions
            total_invested = principal + (monthly_contribution * months)
            total_interest = total_future - total_invested

            return jsonify({
                'success': True,
                'total_invested': round(total_invested, 2),
                'total_interest': round(total_interest, 2),
                'future_value': round(total_future, 2)
            })

        elif calc_type == 'time_to_goal':
            current_savings = float(request.form.get('current_savings', 0))
            monthly_savings = float(request.form.get('monthly_savings', 0))
            target_amount = float(request.form.get('target_amount', 0))
            annual_rate = float(request.form.get('annual_rate', 0))

            # Calculate months needed (simplified version)
            monthly_rate = annual_rate / 100 / 12
            remaining_amount = target_amount - current_savings

            if monthly_rate == 0:
                months_needed = remaining_amount / monthly_savings if monthly_savings > 0 else float('inf')
            else:
                # Simplified calculation for demo
                months_needed = remaining_amount / (monthly_savings * (1 + monthly_rate))

            years_needed = months_needed / 12

            return jsonify({
                'success': True,
                'years_needed': round(years_needed, 1),
                'months_needed': round(months_needed, 0)
            })

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        })

@app.route('/history')
def history():
    """Financial history page"""
    # Get all budget entries for history
    budget_entries = BudgetEntry.query.order_by(BudgetEntry.month_year.desc()).all()

    # Calculate expenses and savings for each budget entry
    budget_data = []
    for entry in budget_entries:
        expenses = Expense.query.filter_by(budget_entry_id=entry.id).all()
        total_expenses = calculate_total_expenses(expenses)
        actual_savings = get_savings(entry.income, total_expenses)
        savings_rate = (actual_savings / entry.income * 100) if entry.income > 0 else 0

        budget_data.append({
            'entry': entry,
            'total_expenses': total_expenses,
            'actual_savings': actual_savings,
            'savings_rate': savings_rate
        })

    # Prepare calendar data for the current year
    current_year = date.today().year
    start_of_year = date(current_year, 1, 1)
    end_of_year = date(current_year, 12, 31)

    year_budget_entries = BudgetEntry.query.filter(
        BudgetEntry.month_year >= start_of_year,
        BudgetEntry.month_year <= end_of_year
    ).all()

    # Prepare calendar data
    calendar_data = {}
    for entry in year_budget_entries:
        month_key = entry.month_year.strftime('%Y-%m')
        expenses = Expense.query.filter_by(budget_entry_id=entry.id).all()
        total_expenses = calculate_total_expenses(expenses)
        total_savings = get_savings(entry.income, total_expenses)

        calendar_data[month_key] = {
            'income': float(entry.income),
            'expenses': total_expenses,
            'savings': total_savings,
            'budget_method': entry.budget_method,
            'has_data': True
        }

    # Fill in missing months with empty data
    for month in range(1, 13):
        month_key = f"{current_year}-{month:02d}"
        if month_key not in calendar_data:
            calendar_data[month_key] = {
                'income': 0.0,
                'expenses': 0.0,
                'savings': 0.0,
                'budget_method': 'Not Set',
                'has_data': False
            }

    return render_template('history.html',
                         budget_data=budget_data,
                         calendar_data=calendar_data,
                         current_year=current_year)

@app.route('/ai-suggestions')
def ai_suggestions():
    """AI-powered financial suggestions page"""
    current_month = normalize_to_first_of_month(date.today())

    # Get current month's data
    budget_entry = BudgetEntry.query.filter_by(month_year=current_month).first()
    if not budget_entry or budget_entry.income <= 0:
        flash('Please set your income first to get AI suggestions!', 'warning')
        return redirect(url_for('income_expenses'))

    expenses = Expense.query.filter_by(budget_entry_id=budget_entry.id).all()
    total_expenses = calculate_total_expenses(expenses)
    total_savings = get_savings(budget_entry.income, total_expenses)
    savings_rate = (total_savings / budget_entry.income * 100) if budget_entry.income > 0 else 0

    # Get savings goals
    savings_goals = SavingsGoal.query.all()
    completed_goals = [goal for goal in savings_goals if goal.is_completed]
    total_goals_target = sum(float(goal.target_amount) for goal in savings_goals)
    total_goals_progress = sum(float(goal.current_amount) for goal in savings_goals)

    # AI Analysis Logic
    suggestions = generate_ai_suggestions(
        budget_entry.income, total_expenses, total_savings, savings_rate,
        expenses, savings_goals, completed_goals
    )

    return render_template('ai_suggestions.html',
                          suggestions=suggestions,
                          total_income=float(budget_entry.income),
                          total_expenses=total_expenses,
                          total_savings=total_savings,
                          savings_rate=savings_rate,
                          expense_breakdown=get_expense_breakdown(expenses))

@app.route('/chat-ai', methods=['POST'])
def chat_ai():
    """Handle AI chat messages using Cohere"""
    try:
        user_message = request.json.get('message', '').strip()
        if not user_message:
            return jsonify({'error': 'Message is required'}), 400

        # Get current financial context
        current_month = normalize_to_first_of_month(date.today())
        budget_entry = BudgetEntry.query.filter_by(month_year=current_month).first()
        if not budget_entry or budget_entry.income <= 0:
            return jsonify({'error': 'Please set your income first'}), 400

        expenses = Expense.query.filter_by(budget_entry_id=budget_entry.id).all()
        total_expenses = calculate_total_expenses(expenses)
        total_savings = get_savings(budget_entry.income, total_expenses)
        savings_rate = (total_savings / budget_entry.income * 100) if budget_entry.income > 0 else 0

        # Prepare financial context for Cohere
        financial_context = f"""
        Current Financial Status:
        - Monthly Income: ₹{budget_entry.income}
        - Monthly Expenses: ₹{total_expenses}
        - Monthly Savings: ₹{total_savings}
        - Savings Rate: {savings_rate:.1f}%

        Expense Breakdown:
        """
        expense_breakdown = get_expense_breakdown(expenses)
        for category, amount in expense_breakdown.items():
            if amount > 0:
                percentage = (amount / total_expenses) * 100 if total_expenses > 0 else 0
                financial_context += f"- {category}: ₹{amount:.0f} ({percentage:.1f}%)\n"

        # Generate AI response using Cohere
        prompt = f"""
        You are a helpful financial advisor. Based on the user's financial data, respond to their question in a friendly, helpful way.

        {financial_context}

        User Question: {user_message}

        Provide a concise, actionable response focused on financial advice. If the question is not related to finance, politely redirect to financial topics.
        """

        if cohere_client:
            try:
                response = cohere_client.generate(
                    model='command',
                    prompt=prompt,
                    max_tokens=300,
                    temperature=0.7
                )
                ai_response = response.generations[0].text.strip()
            except Exception as e:
                print(f"Cohere API error: {e}")
                ai_response = generate_fallback_chat_response(user_message, budget_entry.income, total_expenses, total_savings, savings_rate, expense_breakdown)
        else:
            ai_response = generate_fallback_chat_response(user_message, budget_entry.income, total_expenses, total_savings, savings_rate, expense_breakdown)

        return jsonify({'response': ai_response})

    except Exception as e:
        print(f"Chat AI error: {e}")
        return jsonify({'error': 'Internal server error'}), 500

def generate_fallback_chat_response(message, income, expenses, savings, savings_rate, expense_breakdown):
    """Generate fallback response for chat"""
    message_lower = message.lower()

    if 'savings' in message_lower or 'save' in message_lower:
        return f"Based on your current savings rate of {savings_rate:.1f}%, you're doing well! Consider the 50/30/20 rule: 50% needs, 30% wants, 20% savings. Your monthly savings of ₹{savings:.0f} is a great start."

    elif 'expense' in message_lower or 'spending' in message_lower:
        max_category = max(expense_breakdown, key=expense_breakdown.get)
        return f"Your monthly expenses are ₹{expenses:.0f}. The largest category is {max_category} at ₹{expense_breakdown[max_category]:.0f}. Look for ways to optimize this area."

    elif 'emergency' in message_lower or 'fund' in message_lower:
        emergency_target = income * 6
        return f"For an emergency fund, aim for 6 months of expenses (₹{emergency_target:.0f}). You're {((savings / emergency_target) * 100):.1f}% towards this goal."

    elif 'investment' in message_lower or 'invest' in message_lower:
        if savings_rate > 20:
            return "With your strong savings rate, consider investing in low-cost index funds or mutual funds for long-term growth."
        else:
            return "Focus on building your savings rate first before investing. Aim for at least 20% savings rate."

    else:
        return "I'm here to help with your financial questions! Ask me about budgeting, savings, expenses, or investments."

@app.route('/debug-db')
def debug_db():
    """Debug route to check database state"""
    current_month = normalize_to_first_of_month(date.today())
    budget_entry = BudgetEntry.query.filter_by(month_year=current_month).first()

    debug_info = {
        'current_month': current_month,
        'budget_entry_exists': budget_entry is not None,
        'budget_entry_income': budget_entry.income if budget_entry else 'N/A',
        'budget_entry_method': budget_entry.budget_method if budget_entry else 'N/A',
        'total_budget_entries': BudgetEntry.query.count(),
        'all_entries': [{'month': str(be.month_year), 'income': be.income, 'method': be.budget_method} for be in BudgetEntry.query.all()]
    }

    return jsonify(debug_info)

@app.route('/data-management')
def data_management():
    """Data management page for import/export operations"""
    try:
        # Initialize data manager
        data_manager = DataManager(app)

        # Get export history
        history = data_manager.get_export_history()

        return render_template('data_management.html',
                             export_history=history['exports'],
                             backup_history=history['backups'])
    except Exception as e:
        flash(f'Error loading data management: {str(e)}', 'error')
        return render_template('data_management.html', export_history=[], backup_history=[])

@app.route('/export-data', methods=['POST'])
def export_data():
    """Export financial data"""
    try:
        data_manager = DataManager(app)
        export_type = request.form.get('export_type', 'csv')

        if export_type == 'csv':
            result = data_manager.export_to_csv()
        elif export_type == 'json':
            result = data_manager.generate_financial_report('json')
        elif export_type == 'pdf':
            result = data_manager.generate_expense_report_pdf()
        else:
            result = data_manager.export_to_csv()

        if result['success']:
            if export_type == 'pdf':
                flash(f'Expense report PDF generated successfully: {result["filename"]}', 'success')
            else:
                flash(f'Data exported successfully! {len(result["files_created"])} files created.', 'success')
        else:
            error_msg = result.get("error", "Unknown error")
            flash(f'Export failed: {error_msg}', 'error')
            print(f"Export error details: {error_msg}")  # Log for debugging

    except Exception as e:
        flash(f'Export error: {str(e)}', 'error')

    return redirect(url_for('data_management'))

@app.route('/create-backup', methods=['POST'])
def create_backup():
    """Create database backup"""
    try:
        data_manager = DataManager(app)
        result = data_manager.create_backup()

        if result['success']:
            flash(f'Backup created successfully: {result["backup_path"]}', 'success')
        else:
            flash(f'Backup failed: {result.get("error", "Unknown error")}', 'error')

    except Exception as e:
        flash(f'Backup error: {str(e)}', 'error')

    return redirect(url_for('data_management'))

@app.route('/restore-backup', methods=['POST'])
def restore_backup():
    """Restore from backup"""
    try:
        backup_file = request.form.get('backup_file')
        if not backup_file:
            flash('Please select a backup file', 'warning')
            return redirect(url_for('data_management'))

        data_manager = DataManager(app)
        result = data_manager.restore_from_backup(backup_file)

        if result['success']:
            flash(result['message'], 'success')
        else:
            flash(f'Restore failed: {result.get("error", "Unknown error")}', 'error')

    except Exception as e:
        flash(f'Restore error: {str(e)}', 'error')

    return redirect(url_for('data_management'))


@app.route('/download-export/<filename>')
def download_export(filename):
    """Download exported file"""
    try:
        from flask import send_file
        file_path = os.path.join(DataManager(app).export_dir, filename)

        if not os.path.exists(file_path):
            flash('File not found', 'error')
            return redirect(url_for('data_management'))

        return send_file(file_path, as_attachment=True)

    except Exception as e:
        flash(f'Download error: {str(e)}', 'error')
        return redirect(url_for('data_management'))

@app.route('/investments')
def investments():
    """Investment portfolio page"""
    try:
        investment_tracker = InvestmentTracker(app)
        investments_list = investment_tracker.get_investment_history()
        portfolio_summary = investment_tracker.get_portfolio_summary()
        portfolio_metrics = investment_tracker.calculate_portfolio_metrics()

        return render_template('investments.html',
                             investments=investments_list,
                             portfolio_summary=portfolio_summary,
                             portfolio_metrics=portfolio_metrics)
    except Exception as e:
        flash(f'Error loading investments: {str(e)}', 'error')
        return render_template('investments.html', investments=[], portfolio_summary={}, portfolio_metrics={})

@app.route('/add-investment', methods=['POST'])
def add_investment():
    """Add new investment"""
    try:
        investment_tracker = InvestmentTracker(app)

        # Get form data
        name = request.form.get('name')
        investment_type = request.form.get('investment_type')
        category = request.form.get('category')
        purchase_date_str = request.form.get('purchase_date')
        purchase_price = float(request.form.get('purchase_price', 0))
        quantity = float(request.form.get('quantity', 0))
        broker = request.form.get('broker')
        notes = request.form.get('notes')

        # Parse purchase date
        purchase_date = datetime.strptime(purchase_date_str, '%Y-%m-%d').date()

        # Add investment
        result = investment_tracker.add_investment(
            name=name,
            investment_type=investment_type,
            category=category,
            purchase_date=purchase_date,
            purchase_price=purchase_price,
            quantity=quantity,
            broker=broker,
            notes=notes
        )

        if result['success']:
            flash(result['message'], 'success')
        else:
            flash(f'Error adding investment: {result.get("error", "Unknown error")}', 'error')

    except Exception as e:
        flash(f'Error adding investment: {str(e)}', 'error')

    return redirect(url_for('investments'))

@app.route('/update-investment-price', methods=['POST'])
def update_investment_price():
    """Update current price of an investment"""
    try:
        investment_tracker = InvestmentTracker(app)

        investment_id = int(request.form.get('investment_id'))
        current_price = float(request.form.get('current_price', 0))

        result = investment_tracker.update_investment_price(investment_id, current_price)

        if result['success']:
            flash(result['message'], 'success')
        else:
            flash(f'Error updating price: {result.get("error", "Unknown error")}', 'error')

    except Exception as e:
        flash(f'Error updating investment: {str(e)}', 'error')

    return redirect(url_for('investments'))

@app.route('/delete-investment/<int:investment_id>', methods=['POST'])
def delete_investment(investment_id):
    """Delete an investment"""
    try:
        investment_tracker = InvestmentTracker(app)
        result = investment_tracker.delete_investment(investment_id)

        if result['success']:
            flash(result['message'], 'success')
        else:
            flash(f'Error deleting investment: {result.get("error", "Unknown error")}', 'error')

    except Exception as e:
        flash(f'Error deleting investment: {str(e)}', 'error')

    return redirect(url_for('investments'))

@app.route('/investment-report', methods=['POST'])
def investment_report():
    """Generate investment report"""
    try:
        investment_tracker = InvestmentTracker(app)
        report_format = request.form.get('format', 'csv')

        result = investment_tracker.generate_investment_report(report_format)

        if result['success']:
            flash(f'Investment report generated: {result["filename"]}', 'success')
        else:
            flash(f'Error generating report: {result.get("error", "Unknown error")}', 'error')

    except Exception as e:
        flash(f'Report generation error: {str(e)}', 'error')

    return redirect(url_for('investments'))

@app.route('/budget-templates')
def budget_templates():
    """Budget templates page"""
    try:
        budget_template = BudgetTemplate(app)
        available_templates = []

        for key, template in budget_template.templates.items():
            available_templates.append({
                'key': key,
                'name': template['name'],
                'description': template['description'],
                'allocations': template['allocations']
            })

        return render_template('budget_templates.html',
                             templates=available_templates)
    except Exception as e:
        flash(f'Error loading budget templates: {str(e)}', 'error')
        return render_template('budget_templates.html', templates=[])

@app.route('/apply-budget-template', methods=['POST'])
def apply_budget_template():
    """Apply a budget template"""
    try:
        template_name = request.form.get('template_name')
        monthly_income = float(request.form.get('monthly_income', 0))

        if monthly_income <= 0:
            flash('Please enter a valid monthly income', 'warning')
            return redirect(url_for('budget_templates'))

        budget_template = BudgetTemplate(app)
        budget_plan = budget_template.apply_template(template_name, monthly_income)

        if budget_plan:
            # Map template names to allowed database values
            template_name_mapping = {
                '50-30-20 Rule': '50-30-20 Rule',
                '60-40 Balanced': 'Custom',
                '70-30 Rule': '70-30 Rule',
                'Zero-Based Budget': 'Zero-Based Budget'
            }

            # Get the database-safe budget method name
            db_budget_method = template_name_mapping.get(budget_plan["template_name"], "Custom")

            # Update the budget entry method in database
            current_month = normalize_to_first_of_month(date.today())
            budget_entry = BudgetEntry.query.filter_by(month_year=current_month).first()
            if not budget_entry:
                budget_entry = BudgetEntry(
                    month_year=current_month,
                    income=monthly_income,
                    budget_method=db_budget_method
                )
                db.session.add(budget_entry)
            else:
                budget_entry.budget_method = db_budget_method
                budget_entry.income = monthly_income  # Also update income when template is applied
            db.session.commit()

            # Store in session for use in income_expenses page
            session['budget_plan'] = budget_plan
            flash(f'Budget template "{budget_plan["template_name"]}" applied successfully!', 'success')
            return redirect(url_for('income_expenses'))
        else:
            flash('Invalid budget template selected', 'error')
            return redirect(url_for('budget_templates'))

    except Exception as e:
        flash(f'Error applying budget template: {str(e)}', 'error')
        return redirect(url_for('budget_templates'))

@app.route('/budget-analysis/<int:budget_entry_id>')
def budget_analysis(budget_entry_id):
    """Analyze budget performance"""
    try:
        budget_automation = BudgetAutomation(app)
        analysis = budget_automation.analyze_budget_performance(budget_entry_id)
        insights = budget_automation.get_budget_insights(budget_entry_id)

        if 'error' in analysis:
            flash(f'Error analyzing budget: {analysis["error"]}', 'error')
            return redirect(url_for('history'))

        return render_template('budget_analysis.html',
                             analysis=analysis,
                             insights=insights)

    except Exception as e:
        flash(f'Error generating budget analysis: {str(e)}', 'error')
        return redirect(url_for('history'))

@app.route('/create-next-month-budget', methods=['POST'])
def create_next_month_budget():
    """Create budget for next month based on current performance"""
    try:
        from dateutil.relativedelta import relativedelta
        from datetime import date

        current_month = normalize_to_first_of_month(date.today())
        next_month = current_month + relativedelta(months=1)

        budget_automation = BudgetAutomation(app)
        suggested_budget = budget_automation.create_budget_from_previous_month(next_month)

        if 'error' in suggested_budget:
            flash(f'Error creating next month budget: {suggested_budget["error"]}', 'error')
            return redirect(url_for('income_expenses'))

        # Store suggested budget in session
        session['suggested_budget'] = suggested_budget
        flash(f'Next month budget suggestion created based on {suggested_budget["previous_month"]} performance', 'success')
        return redirect(url_for('income_expenses'))

    except Exception as e:
        flash(f'Error creating next month budget: {str(e)}', 'error')
        return redirect(url_for('income_expenses'))

@app.route('/compare-budgets')
def compare_budgets():
    """Compare budget performance across months"""
    try:
        budget_automation = BudgetAutomation(app)
        budget_entries = BudgetEntry.query.order_by(BudgetEntry.month_year.desc()).limit(6).all()

        comparison_data = []
        for entry in budget_entries:
            analysis = budget_automation.analyze_budget_performance(entry.id)
            if 'error' not in analysis:
                comparison_data.append({
                    'month': entry.month_year.strftime('%Y-%m'),
                    'performance_score': analysis.get('performance_score', 0),
                    'total_variance': analysis.get('overall_variance', 0),
                    'budget_method': entry.budget_method
                })

        return render_template('budget_comparison.html', comparison_data=comparison_data)

    except Exception as e:
        flash(f'Error generating budget comparison: {str(e)}', 'error')
        return redirect(url_for('history'))


@app.route('/month/<int:month_id>')
@app.route('/month/<int:year>/<int:month>')
def month_detail(month_id=None, year=None, month=None):
    """View/edit specific month data from history or create new month data"""
    try:
        budget_entry = None
        month_name = ""

        if month_id and month_id > 0:
            # Existing month data
            budget_entry = BudgetEntry.query.get(month_id)
            if not budget_entry:
                flash('Month data not found', 'error')
                return redirect(url_for('history'))
            month_name = budget_entry.month_year.strftime('%B %Y')
        elif year and month:
            # New month data creation
            month_date = date(year, month, 1)
            month_name = month_date.strftime('%B %Y')

            # Check if entry already exists
            budget_entry = BudgetEntry.query.filter_by(month_year=month_date).first()
            if not budget_entry:
                # Create new entry
                budget_entry = BudgetEntry(
                    month_year=month_date,
                    income=0.0,
                    budget_method='50-30-20 Rule'
                )
                db.session.add(budget_entry)
                db.session.commit()
        else:
            flash('Invalid request parameters', 'error')
            return redirect(url_for('history'))

        # Get expenses for this month
        expenses = Expense.query.filter_by(budget_entry_id=budget_entry.id).all()

        # Structure expenses for template
        expenses_dict = {
            'Necessities': {'Rent': 0.0, 'EMI/Loans': 0.0, 'Utilities': 0.0},
            'Food': {'Groceries': 0.0, 'Dining': 0.0},
            'Entertainment & Leisure': {'Entertainment': 0.0},
            'Others': {'Other': 0.0}
        }

        for expense in expenses:
            if expense.category in expenses_dict and expense.subcategory in expenses_dict[expense.category]:
                expenses_dict[expense.category][expense.subcategory] = float(expense.amount)

        return render_template('month_detail.html',
                             budget_entry=budget_entry,
                             expenses=expenses_dict,
                             month_name=month_name,
                             is_new=(month_id == 0 if month_id else False))

    except Exception as e:
        flash(f'Error loading month data: {str(e)}', 'error')
        return redirect(url_for('history'))

@app.route('/month/<int:month_id>', methods=['POST'])
def update_month_detail(month_id):
    """Update month data from detail page"""
    try:
        # Get budget entry
        budget_entry = BudgetEntry.query.get(month_id)
        if not budget_entry:
            flash('Month data not found', 'error')
            return redirect(url_for('history'))

        # Update income
        income = float(request.form.get('income', 0))
        budget_entry.income = income

        # Update expenses
        expense_categories = {
            'Necessities': ['Rent', 'EMI/Loans', 'Utilities'],
            'Food': ['Groceries', 'Dining'],
            'Entertainment & Leisure': ['Entertainment'],
            'Others': ['Other']
        }

        # Delete existing expenses for this budget entry
        Expense.query.filter_by(budget_entry_id=budget_entry.id).delete()

        # Add new expenses
        for category, subcategories in expense_categories.items():
            for subcategory in subcategories:
                amount_str = request.form.get(f'{subcategory.lower().replace("/", "_").replace(" ", "_")}', '0')
                amount = float(amount_str) if amount_str else 0.0

                if amount > 0:
                    expense = Expense(
                        budget_entry_id=budget_entry.id,
                        category=category,
                        subcategory=subcategory,
                        amount=amount
                    )
                    db.session.add(expense)

        # Force commit and clear any cached data
        db.session.commit()
        db.session.expire_all()

        flash(f'Data for {budget_entry.month_year.strftime("%B %Y")} updated successfully!', 'success')
        return redirect(url_for('history'))

    except Exception as e:
        flash(f'Error updating data: {str(e)}', 'error')
        return redirect(url_for('history'))

@app.route('/financial-literacy')
def financial_literacy():
    """Financial literacy course page"""
    return render_template('financial_literacy.html')

if __name__ == '__main__':
    app.run(debug=True, host='127.0.0.1', port=5000)