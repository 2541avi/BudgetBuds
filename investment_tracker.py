"""
Investment Portfolio Tracker for Budget buds
Track personal investments and monitor portfolio performance
"""

from datetime import datetime, date
from decimal import Decimal
from flask import current_app
from models_db import db, Investment


class InvestmentTracker:
    """Main class for investment portfolio management"""

    def __init__(self, app=None):
        self.app = app

    def add_investment(self, name, investment_type, category, purchase_date,
                      purchase_price, quantity, broker=None, notes=None):
        """
        Add a new investment to the portfolio

        Args:
            name: Investment name (e.g., "HDFC Index Fund")
            investment_type: Type (stocks, mutual_funds, bonds, etc.)
            category: Category (equity, debt, hybrid, etc.)
            purchase_date: Date of purchase
            purchase_price: Price per unit at purchase
            quantity: Number of units purchased
            broker: Broker/platform name (optional)
            notes: Additional notes (optional)

        Returns:
            dict: Operation result
        """
        try:
            total_invested = purchase_price * quantity

            investment = Investment(
                name=name,
                investment_type=investment_type,
                category=category,
                purchase_date=purchase_date,
                purchase_price=purchase_price,
                quantity=quantity,
                total_invested=total_invested,
                broker=broker,
                notes=notes
            )

            db.session.add(investment)
            db.session.commit()

            return {
                'success': True,
                'investment_id': investment.id,
                'message': f'Investment "{name}" added successfully'
            }

        except Exception as e:
            db.session.rollback()
            return {
                'success': False,
                'error': str(e)
            }

    def update_investment_price(self, investment_id, current_price):
        """
        Update current price of an investment

        Args:
            investment_id: Investment ID
            current_price: Current market price

        Returns:
            dict: Operation result
        """
        try:
            investment = Investment.query.get(investment_id)
            if not investment:
                return {
                    'success': False,
                    'error': 'Investment not found'
                }

            investment.update_current_price(current_price)
            db.session.commit()

            return {
                'success': True,
                'message': f'Price updated for "{investment.name}"',
                'current_value': investment.current_value_calculated,
                'total_return': investment.total_return,
                'total_return_percentage': investment.total_return_percentage
            }

        except Exception as e:
            db.session.rollback()
            return {
                'success': False,
                'error': str(e)
            }

    def get_portfolio_summary(self):
        """
        Get comprehensive portfolio summary

        Returns:
            dict: Portfolio statistics and holdings
        """
        try:
            investments = Investment.query.filter_by(is_active=True).all()

            if not investments:
                return {
                    'total_invested': 0,
                    'total_current_value': 0,
                    'total_returns': 0,
                    'total_returns_percentage': 0,
                    'holdings_count': 0,
                    'top_performers': [],
                    'worst_performers': [],
                    'category_allocation': {},
                    'type_allocation': {}
                }

            # Calculate totals
            total_invested = sum(inv.total_invested for inv in investments)
            total_current_value = sum(inv.current_value_calculated for inv in investments)
            total_returns = total_current_value - total_invested
            total_returns_percentage = (total_returns / total_invested * 100) if total_invested > 0 else 0

            # Category allocation
            category_allocation = {}
            for inv in investments:
                if inv.category not in category_allocation:
                    category_allocation[inv.category] = 0
                category_allocation[inv.category] += inv.current_value_calculated

            # Type allocation
            type_allocation = {}
            for inv in investments:
                if inv.investment_type not in type_allocation:
                    type_allocation[inv.investment_type] = 0
                type_allocation[inv.investment_type] += inv.current_value_calculated

            # Performance ranking
            performers = []
            for inv in investments:
                if inv.current_price:  # Only include investments with current prices
                    performers.append({
                        'name': inv.name,
                        'return_percentage': inv.total_return_percentage,
                        'current_value': inv.current_value_calculated,
                        'invested': inv.total_invested
                    })

            # Sort by performance
            performers.sort(key=lambda x: x['return_percentage'], reverse=True)
            top_performers = performers[:5]
            worst_performers = performers[-5:]

            return {
                'total_invested': total_invested,
                'total_current_value': total_current_value,
                'total_returns': total_returns,
                'total_returns_percentage': total_returns_percentage,
                'holdings_count': len(investments),
                'top_performers': top_performers,
                'worst_performers': worst_performers,
                'category_allocation': category_allocation,
                'type_allocation': type_allocation,
                'last_updated': datetime.now().isoformat()
            }

        except Exception as e:
            current_app.logger.error(f"Error getting portfolio summary: {str(e)}")
            return {
                'error': str(e)
            }

    def get_investment_details(self, investment_id):
        """
        Get detailed information about a specific investment

        Args:
            investment_id: Investment ID

        Returns:
            dict: Investment details or None if not found
        """
        try:
            investment = Investment.query.get(investment_id)
            if not investment:
                return None

            return {
                'id': investment.id,
                'name': investment.name,
                'investment_type': investment.investment_type,
                'category': investment.category,
                'purchase_date': investment.purchase_date.isoformat(),
                'purchase_price': investment.purchase_price,
                'quantity': investment.quantity,
                'total_invested': investment.total_invested,
                'current_price': investment.current_price,
                'current_value': investment.current_value_calculated,
                'total_return': investment.total_return,
                'total_return_percentage': investment.total_return_percentage,
                'is_profit': investment.is_profit,
                'broker': investment.broker,
                'notes': investment.notes,
                'last_updated': investment.last_updated.isoformat() if investment.last_updated else None
            }

        except Exception as e:
            current_app.logger.error(f"Error getting investment details: {str(e)}")
            return None

    def delete_investment(self, investment_id):
        """
        Delete an investment (soft delete by marking as inactive)

        Args:
            investment_id: Investment ID

        Returns:
            dict: Operation result
        """
        try:
            investment = Investment.query.get(investment_id)
            if not investment:
                return {
                    'success': False,
                    'error': 'Investment not found'
                }

            investment.is_active = False
            investment.updated_at = datetime.utcnow()
            db.session.commit()

            return {
                'success': True,
                'message': f'Investment "{investment.name}" removed from portfolio'
            }

        except Exception as e:
            db.session.rollback()
            return {
                'success': False,
                'error': str(e)
            }

    def get_investment_history(self):
        """
        Get all investments for display

        Returns:
            list: List of investment dictionaries
        """
        try:
            investments = Investment.query.filter_by(is_active=True).order_by(Investment.created_at.desc()).all()

            history = []
            for inv in investments:
                history.append({
                    'id': inv.id,
                    'name': inv.name,
                    'type': inv.investment_type,
                    'category': inv.category,
                    'purchase_date': inv.purchase_date.strftime('%Y-%m-%d'),
                    'invested': inv.total_invested,
                    'current_value': inv.current_value_calculated,
                    'returns': inv.total_return,
                    'returns_percentage': inv.total_return_percentage,
                    'is_profit': inv.is_profit,
                    'last_updated': inv.last_updated.strftime('%Y-%m-%d %H:%M') if inv.last_updated else 'Never'
                })

            return history

        except Exception as e:
            current_app.logger.error(f"Error getting investment history: {str(e)}")
            return []

    def calculate_portfolio_metrics(self):
        """
        Calculate advanced portfolio metrics

        Returns:
            dict: Portfolio metrics and analytics
        """
        try:
            investments = Investment.query.filter_by(is_active=True).all()

            if not investments:
                return {
                    'diversification_score': 0,
                    'risk_level': 'None',
                    'recommended_allocation': {},
                    'rebalancing_needed': False
                }

            # Calculate diversification score (0-100)
            categories = set(inv.category for inv in investments)
            types = set(inv.investment_type for inv in investments)

            # Simple diversification score based on variety
            category_score = min(100, len(categories) * 25)  # Max 100 for 4+ categories
            type_score = min(100, len(types) * 33)  # Max 100 for 3+ types
            diversification_score = (category_score + type_score) / 2

            # Determine risk level
            equity_investments = [inv for inv in investments if inv.category == 'equity']
            equity_percentage = sum(inv.current_value_calculated for inv in equity_investments) / sum(inv.current_value_calculated for inv in investments) * 100 if investments else 0

            if equity_percentage > 70:
                risk_level = 'High'
            elif equity_percentage > 40:
                risk_level = 'Medium'
            else:
                risk_level = 'Low'

            # Recommended allocation (simple rule-based)
            age = 30  # Default age - in real app, get from user profile
            recommended_equity = max(40, 100 - age)  # Simple age-based allocation

            recommended_allocation = {
                'equity': recommended_equity,
                'debt': 100 - recommended_equity
            }

            # Check if rebalancing needed
            current_equity = equity_percentage
            rebalancing_needed = abs(current_equity - recommended_equity) > 10

            return {
                'diversification_score': round(diversification_score, 1),
                'risk_level': risk_level,
                'current_allocation': {
                    'equity': round(equity_percentage, 1),
                    'debt': round(100 - equity_percentage, 1)
                },
                'recommended_allocation': recommended_allocation,
                'rebalancing_needed': rebalancing_needed,
                'rebalancing_suggestion': f'Consider adjusting equity allocation from {current_equity:.1f}% to {recommended_equity}%' if rebalancing_needed else 'Portfolio allocation looks good'
            }

        except Exception as e:
            current_app.logger.error(f"Error calculating portfolio metrics: {str(e)}")
            return {
                'error': str(e)
            }

    def generate_investment_report(self, format='csv'):
        """
        Generate investment portfolio report

        Args:
            format: Report format ('csv' or 'json')

        Returns:
            dict: Report generation result
        """
        try:
            investments = Investment.query.filter_by(is_active=True).all()
            summary = self.get_portfolio_summary()
            metrics = self.calculate_portfolio_metrics()

            if format.lower() == 'json':
                report_data = {
                    'generated_at': datetime.now().isoformat(),
                    'summary': summary,
                    'metrics': metrics,
                    'investments': []
                }

                for inv in investments:
                    report_data['investments'].append({
                        'name': inv.name,
                        'type': inv.investment_type,
                        'category': inv.category,
                        'invested': inv.total_invested,
                        'current_value': inv.current_value_calculated,
                        'returns': inv.total_return,
                        'returns_percentage': inv.total_return_percentage
                    })

                import json
                filename = f"investment_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"

                with open(f"exports/{filename}", 'w', encoding='utf-8') as f:
                    json.dump(report_data, f, indent=2, ensure_ascii=False)

                return {
                    'success': True,
                    'filename': filename,
                    'format': 'json'
                }

            else:  # CSV format
                import csv
                filename = f"investment_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"

                with open(f"exports/{filename}", 'w', newline='', encoding='utf-8') as csvfile:
                    writer = csv.writer(csvfile)

                    # Header
                    writer.writerow(['Investment Portfolio Report'])
                    writer.writerow([f'Generated: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}'])
                    writer.writerow([])

                    # Summary
                    writer.writerow(['PORTFOLIO SUMMARY'])
                    writer.writerow(['Metric', 'Value'])
                    writer.writerow(['Total Invested', f'₹{summary["total_invested"]:,.2f}'])
                    writer.writerow(['Current Value', f'₹{summary["total_current_value"]:,.2f}'])
                    writer.writerow(['Total Returns', f'₹{summary["total_returns"]:,.2f}'])
                    writer.writerow(['Returns %', f'{summary["total_returns_percentage"]:.2f}%'])
                    writer.writerow(['Holdings', summary['holdings_count']])
                    writer.writerow([])

                    # Individual investments
                    writer.writerow(['INVESTMENT DETAILS'])
                    writer.writerow(['Name', 'Type', 'Category', 'Invested', 'Current Value', 'Returns', 'Returns %'])

                    for inv in investments:
                        writer.writerow([
                            inv.name,
                            inv.investment_type,
                            inv.category,
                            f'₹{inv.total_invested:.2f}',
                            f'₹{inv.current_value_calculated:.2f}',
                            f'₹{inv.total_return:.2f}',
                            f'{inv.total_return_percentage:.2f}%'
                        ])

                return {
                    'success': True,
                    'filename': filename,
                    'format': 'csv'
                }

        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }