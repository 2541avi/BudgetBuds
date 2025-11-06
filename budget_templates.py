"""
Enhanced Budget Templates for Budget buds
Provides budget templates and automation for better financial planning
"""

from datetime import datetime
from flask import current_app
from models_db import db, BudgetEntry, Expense


class BudgetTemplate:
    """Manages budget templates and automation"""

    def __init__(self, app=None):
        self.app = app
        self.templates = {
            '50_30_20': {
                'name': '50-30-20 Rule',
                'description': '50% Needs, 30% Wants, 20% Savings',
                'allocations': {
                    'Necessities': 50,
                    'Food': 0,
                    'Entertainment & Leisure': 30,
                    'Others': 20
                }
            },
            '60_40_balanced': {
                'name': 'Custom',
                'description': '60% Essentials, 40% Discretionary (Balanced Approach)',
                'allocations': {
                    'Necessities': 60,
                    'Food': 25,
                    'Entertainment & Leisure': 15,
                    'Others': 0
                }
            },
            '70_30_conservative': {
                'name': '70-30 Rule',
                'description': '70% Essentials, 30% Savings & Leisure (Conservative)',
                'allocations': {
                    'Necessities': 70,
                    'Food': 20,
                    'Entertainment & Leisure': 10,
                    'Others': 0
                }
            },
            'zero_based': {
                'name': 'Zero-Based Budget',
                'description': 'Every rupee is assigned a purpose',
                'allocations': {
                    'Necessities': 0,  # Custom allocation
                    'Food': 0,        # Custom allocation
                    'Entertainment & Leisure': 0,  # Custom allocation
                    'Others': 0       # Custom allocation
                }
            }
        }

    def apply_template(self, template_name, monthly_income):
        """
        Apply a budget template to generate expense allocations

        Args:
            template_name: Name of the template to apply
            monthly_income: Monthly income amount

        Returns:
            dict: Budget allocations by category
        """
        if template_name not in self.templates:
            return None

        template = self.templates[template_name]
        allocations = {}

        for category, percentage in template['allocations'].items():
            if percentage > 0:
                allocations[category] = (monthly_income * percentage) / 100
            else:
                # For zero-based or custom templates, use default values
                allocations[category] = 0

        return {
            'template_name': template['name'],
            'description': template['description'],
            'monthly_income': monthly_income,
            'allocations': allocations,
            'total_allocated': sum(allocations.values())
        }

    def create_custom_template(self, name, description, allocations):
        """
        Create a custom budget template

        Args:
            name: Template name
            description: Template description
            allocations: Dict of category allocations

        Returns:
            dict: Created template info
        """
        # Validate allocations sum to 100%
        total_percentage = sum(allocations.values())
        if total_percentage != 100:
            return {
                'success': False,
                'error': f'Allocations must sum to 100%. Current total: {total_percentage}%'
            }

        custom_template = {
            'name': name,
            'description': description,
            'allocations': allocations
        }

        # In a real application, you'd save this to a database or file
        # For now, we'll just return the template
        return {
            'success': True,
            'template': custom_template
        }

    def compare_actual_vs_budget(self, budget_allocations, actual_expenses):
        """
        Compare actual spending vs. budget allocations

        Args:
            budget_allocations: Planned budget by category
            actual_expenses: Actual expenses by category

        Returns:
            dict: Variance analysis
        """
        comparison = {}

        for category in budget_allocations:
            planned = budget_allocations.get(category, 0)
            actual = actual_expenses.get(category, 0)
            variance = actual - planned
            variance_percentage = (variance / planned * 100) if planned > 0 else 0

            comparison[category] = {
                'planned': planned,
                'actual': actual,
                'variance': variance,
                'variance_percentage': variance_percentage,
                'status': 'under' if variance < 0 else 'over' if variance > 0 else 'on_track'
            }

        return comparison

    def suggest_improvements(self, spending_history, current_budget):
        """
        Analyze spending patterns and suggest budget improvements

        Args:
            spending_history: Historical spending data
            current_budget: Current budget allocations

        Returns:
            dict: Improvement suggestions
        """
        suggestions = []

        # Analyze each category
        for category in current_budget:
            if category in spending_history:
                avg_spending = sum(spending_history[category]) / len(spending_history[category])
                budget_amount = current_budget[category]

                if avg_spending > budget_amount * 1.2:  # Consistently over budget
                    suggestions.append({
                        'category': category,
                        'issue': 'Consistently over budget',
                        'current_budget': budget_amount,
                        'average_spending': avg_spending,
                        'suggestion': f'Consider increasing {category} budget by ₹{avg_spending - budget_amount:.0f} or reducing spending',
                        'priority': 'high'
                    })

                elif avg_spending < budget_amount * 0.8:  # Consistently under budget
                    suggestions.append({
                        'category': category,
                        'issue': 'Consistently under budget',
                        'current_budget': budget_amount,
                        'average_spending': avg_spending,
                        'suggestion': f'Consider reducing {category} budget by ₹{budget_amount - avg_spending:.0f} to optimize savings',
                        'priority': 'medium'
                    })

        # Overall suggestions
        total_budget = sum(current_budget.values())
        total_spending = sum(sum(cat_spending) / len(cat_spending) for cat_spending in spending_history.values())

        if total_spending > total_budget * 1.1:
            suggestions.append({
                'category': 'Overall',
                'issue': 'Total spending exceeds budget',
                'suggestion': 'Consider reviewing all categories for potential savings or increasing overall budget',
                'priority': 'high'
            })

        return suggestions

    def get_template_recommendations(self, user_profile):
        """
        Recommend budget templates based on user profile

        Args:
            user_profile: Dict with user financial information

        Returns:
            list: Recommended template names with reasons
        """
        recommendations = []

        # Analyze user situation
        monthly_income = user_profile.get('monthly_income', 0)
        current_savings_rate = user_profile.get('savings_rate', 0)
        financial_goals = user_profile.get('financial_goals', [])

        # High savings rate - recommend aggressive savings
        if current_savings_rate > 25:
            recommendations.append({
                'template': '50_30_20',
                'reason': 'Your high savings rate suggests you can benefit from structured allocation',
                'confidence': 'high'
            })

        # Low savings rate - recommend conservative approach
        elif current_savings_rate < 10:
            recommendations.append({
                'template': '70_30_conservative',
                'reason': 'Conservative approach to help build savings discipline',
                'confidence': 'high'
            })

        # Has specific goals - recommend balanced approach
        if financial_goals and len(financial_goals) > 0:
            recommendations.append({
                'template': '50_30_20',
                'reason': 'Balanced approach suitable for goal-oriented financial planning',
                'confidence': 'medium'
            })

        # Default recommendation
        if not recommendations:
            recommendations.append({
                'template': '60_40',
                'reason': 'Balanced approach suitable for most financial situations',
                'confidence': 'medium'
            })

        return recommendations


class BudgetAutomation:
    """Handles budget automation and smart suggestions"""

    def __init__(self, app=None):
        self.app = app
        self.template_manager = BudgetTemplate(app)

    def generate_monthly_budget(self, template_name, monthly_income, custom_adjustments=None):
        """
        Generate a complete monthly budget based on template

        Args:
            template_name: Template to use
            monthly_income: Monthly income
            custom_adjustments: Optional custom category adjustments

        Returns:
            dict: Complete budget with subcategories
        """
        # Apply base template
        budget_plan = self.template_manager.apply_template(template_name, monthly_income)

        if not budget_plan:
            return None

        # Define typical subcategories for each main category
        subcategory_defaults = {
            'Necessities': {
                'Rent': 0.4,      # 40% of necessities
                'EMI/Loans': 0.3, # 30% of necessities
                'Utilities': 0.3  # 30% of necessities
            },
            'Food': {
                'Groceries': 0.7, # 70% of food budget
                'Dining': 0.3     # 30% of food budget
            },
            'Entertainment & Leisure': {
                'Entertainment': 1.0  # 100% for now
            },
            'Others': {
                'Other': 1.0  # 100% for now
            }
        }

        # Generate detailed budget
        detailed_budget = {}

        for category, amount in budget_plan['allocations'].items():
            if category in subcategory_defaults:
                detailed_budget[category] = {}
                total_category_amount = amount

                for subcategory, percentage in subcategory_defaults[category].items():
                    subcategory_amount = total_category_amount * percentage
                    detailed_budget[category][subcategory] = round(subcategory_amount, 2)

        # Apply custom adjustments if provided
        if custom_adjustments:
            for category, adjustments in custom_adjustments.items():
                if category in detailed_budget:
                    for subcategory, new_amount in adjustments.items():
                        if subcategory in detailed_budget[category]:
                            detailed_budget[category][subcategory] = new_amount

        return {
            'template': budget_plan,
            'detailed_budget': detailed_budget,
            'generated_at': datetime.now().isoformat()
        }

    def analyze_budget_performance(self, budget_entry_id):
        """
        Analyze how well actual spending matched the budget

        Args:
            budget_entry_id: Budget entry to analyze

        Returns:
            dict: Performance analysis
        """
        try:
            budget_entry = BudgetEntry.query.get(budget_entry_id)
            if not budget_entry:
                return {'error': 'Budget entry not found'}

            expenses = Expense.query.filter_by(budget_entry_id=budget_entry_id).all()

            # Calculate actual spending by category
            actual_spending = {}
            for expense in expenses:
                if expense.category not in actual_spending:
                    actual_spending[expense.category] = 0
                actual_spending[expense.category] += float(expense.amount)

            # Get budget method and generate expected allocations
            template_name = budget_entry.budget_method.lower().replace(' ', '_').replace('-', '_')
            if template_name in ['50_30_20_rule', '503020']:
                template_name = '50_30_20'

            budget_allocations = self.template_manager.apply_template(template_name, budget_entry.income)
            if budget_allocations:
                planned_allocations = budget_allocations['allocations']
            else:
                # Fallback: equal distribution
                categories = ['Necessities', 'Food', 'Entertainment & Leisure', 'Others']
                planned_allocations = {cat: budget_entry.income / len(categories) for cat in categories}

            # Compare actual vs planned
            comparison = self.template_manager.compare_actual_vs_budget(planned_allocations, actual_spending)

            # Calculate overall performance
            total_planned = sum(planned_allocations.values())
            total_actual = sum(actual_spending.values())
            overall_variance = total_actual - total_planned

            return {
                'budget_entry_id': budget_entry_id,
                'month_year': budget_entry.month_year.strftime('%Y-%m'),
                'income': budget_entry.income,
                'budget_method': budget_entry.budget_method,
                'planned_allocations': planned_allocations,
                'actual_spending': actual_spending,
                'category_comparison': comparison,
                'total_planned': total_planned,
                'total_actual': total_actual,
                'overall_variance': overall_variance,
                'performance_score': self._calculate_performance_score(comparison)
            }

        except Exception as e:
            return {'error': str(e)}

    def _calculate_performance_score(self, comparison):
        """
        Calculate a performance score based on budget adherence

        Args:
            comparison: Category comparison data

        Returns:
            float: Performance score (0-100)
        """
        if not comparison:
            return 0

        total_score = 0
        categories_count = len(comparison)

        for category_data in comparison.values():
            variance_percentage = abs(category_data['variance_percentage'])

            if variance_percentage <= 10:  # Within 10%
                score = 100
            elif variance_percentage <= 25:  # Within 25%
                score = 75
            elif variance_percentage <= 50:  # Within 50%
                score = 50
            else:  # Over 50%
                score = 25

            total_score += score

        return round(total_score / categories_count, 1) if categories_count > 0 else 0

    def get_budget_insights(self, budget_entry_id):
        """
        Generate insights and suggestions for budget improvement

        Args:
            budget_entry_id: Budget entry to analyze

        Returns:
            dict: Insights and recommendations
        """
        try:
            performance = self.analyze_budget_performance(budget_entry_id)

            if 'error' in performance:
                return performance

            insights = {
                'performance_summary': '',
                'top_issues': [],
                'improvement_suggestions': [],
                'next_month_recommendations': []
            }

            # Generate performance summary
            score = performance['performance_score']
            if score >= 80:
                insights['performance_summary'] = 'Excellent budget adherence! You\'re staying well within your planned spending.'
            elif score >= 60:
                insights['performance_summary'] = 'Good budget performance. Minor adjustments could improve your financial control.'
            elif score >= 40:
                insights['performance_summary'] = 'Moderate budget performance. Consider reviewing spending in over-budget categories.'
            else:
                insights['performance_summary'] = 'Budget needs attention. Significant variances detected in multiple categories.'

            # Identify top issues
            for category, data in performance['category_comparison'].items():
                if data['variance_percentage'] > 20:  # Over budget by more than 20%
                    insights['top_issues'].append({
                        'category': category,
                        'variance_percentage': data['variance_percentage'],
                        'amount_over': data['variance']
                    })

            # Sort by variance percentage
            insights['top_issues'].sort(key=lambda x: x['variance_percentage'], reverse=True)

            # Generate improvement suggestions
            for issue in insights['top_issues'][:3]:  # Top 3 issues
                if issue['variance_percentage'] > 50:
                    suggestion = f"Significantly over budget in {issue['category']} by ₹{issue['amount_over']:,.0f}. Consider setting stricter spending limits."
                elif issue['variance_percentage'] > 25:
                    suggestion = f"Over budget in {issue['category']} by ₹{issue['amount_over']:,.0f}. Review and adjust your allocation."
                else:
                    suggestion = f"Minor overrun in {issue['category']}. Monitor this category closely next month."

                insights['improvement_suggestions'].append(suggestion)

            # Next month recommendations
            if performance['overall_variance'] > 0:
                insights['next_month_recommendations'].append(
                    f"Consider reducing overall budget by ₹{performance['overall_variance']:,.0f} or increasing income to match spending."
                )
            else:
                insights['next_month_recommendations'].append(
                    f"Great job staying under budget by ₹{abs(performance['overall_variance']):,.0f}! Consider allocating surplus to savings."
                )

            return insights

        except Exception as e:
            return {'error': str(e)}

    def create_budget_from_previous_month(self, current_month_year, adjustment_factor=0.05):
        """
        Create budget for current month based on previous month's performance

        Args:
            current_month_year: Date for the new budget
            adjustment_factor: Factor to adjust budget based on performance

        Returns:
            dict: Suggested budget for the month
        """
        try:
            # Get previous month's budget entry
            from dateutil.relativedelta import relativedelta
            previous_month = current_month_year - relativedelta(months=1)

            previous_entry = BudgetEntry.query.filter_by(month_year=previous_month).first()

            if not previous_entry:
                return {'error': 'No previous month data available'}

            # Get previous month's performance
            performance = self.analyze_budget_performance(previous_entry.id)

            if 'error' in performance:
                return performance

            # Get current month's budget entry (create if doesn't exist)
            current_entry = BudgetEntry.query.filter_by(month_year=current_month_year).first()
            if not current_entry:
                current_entry = BudgetEntry(
                    month_year=current_month_year,
                    income=previous_entry.income,  # Assume same income
                    budget_method=previous_entry.budget_method
                )
                db.session.add(current_entry)
                db.session.commit()

            # Generate suggested budget based on performance
            suggested_allocations = performance['planned_allocations'].copy()

            # Adjust based on performance
            for category, data in performance['category_comparison'].items():
                if category in suggested_allocations:
                    if data['variance_percentage'] > 20:  # Significantly over budget
                        # Reduce next month's budget for this category
                        adjustment = suggested_allocations[category] * adjustment_factor
                        suggested_allocations[category] -= adjustment
                    elif data['variance_percentage'] < -20:  # Significantly under budget
                        # Could increase budget or redirect to savings
                        pass  # Keep current allocation

            return {
                'current_month': current_month_year.strftime('%Y-%m'),
                'previous_month': previous_month.strftime('%Y-%m'),
                'base_income': current_entry.income,
                'suggested_allocations': suggested_allocations,
                'performance_score': performance['performance_score'],
                'adjustments_made': 'Based on previous month performance'
            }

        except Exception as e:
            return {'error': str(e)}