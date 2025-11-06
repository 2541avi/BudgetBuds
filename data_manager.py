"""
Data Import/Export Manager for Budget buds
Provides essential data management functionality for personal finance
"""

import csv
import json
import os
from datetime import datetime
from flask import current_app
from models_db import db, BudgetEntry, Expense, SavingsGoal
from reportlab.lib.pagesizes import letter, A4
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT


class DataManager:
    """Handles all data import/export operations for personal finance data"""

    def __init__(self, app=None):
        self.app = app
        self.export_dir = "exports"
        self.backup_dir = "backups"

        # Create directories if they don't exist
        if app:
            self._create_directories()

    def _create_directories(self):
        """Create necessary directories for exports and backups"""
        os.makedirs(self.export_dir, exist_ok=True)
        os.makedirs(self.backup_dir, exist_ok=True)

    def export_to_csv(self, filename=None):
        """
        Export all financial data to CSV files

        Returns:
            dict: Status and file paths of exported data
        """
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"financial_data_{timestamp}"

        export_info = {
            'success': True,
            'files_created': [],
            'errors': []
        }

        try:
            # Export Budget Entries
            budget_file = os.path.join(self.export_dir, f"{filename}_budget.csv")
            with open(budget_file, 'w', newline='', encoding='utf-8') as csvfile:
                fieldnames = ['id', 'month_year', 'income', 'budget_method', 'created_at', 'updated_at']
                writer = csv.DictWriter(csvfile, fieldnames=fieldnames)

                writer.writeheader()
                for entry in BudgetEntry.query.all():
                    writer.writerow({
                        'id': entry.id,
                        'month_year': entry.month_year.isoformat() if entry.month_year else '',
                        'income': entry.income,
                        'budget_method': entry.budget_method,
                        'created_at': entry.created_at.isoformat() if entry.created_at else '',
                        'updated_at': entry.updated_at.isoformat() if entry.updated_at else ''
                    })

            export_info['files_created'].append(budget_file)
            current_app.logger.info(f"Exported {BudgetEntry.query.count()} budget entries to {budget_file}")

            # Export Expenses
            expense_file = os.path.join(self.export_dir, f"{filename}_expenses.csv")
            with open(expense_file, 'w', newline='', encoding='utf-8') as csvfile:
                fieldnames = ['id', 'budget_entry_id', 'category', 'subcategory', 'amount', 'description', 'created_at']
                writer = csv.DictWriter(csvfile, fieldnames=fieldnames)

                writer.writeheader()
                for expense in Expense.query.all():
                    writer.writerow({
                        'id': expense.id,
                        'budget_entry_id': expense.budget_entry_id,
                        'category': expense.category,
                        'subcategory': expense.subcategory,
                        'amount': expense.amount,
                        'description': expense.description or '',
                        'created_at': expense.created_at.isoformat() if expense.created_at else ''
                    })

            export_info['files_created'].append(expense_file)
            current_app.logger.info(f"Exported {Expense.query.count()} expenses to {expense_file}")

            # Export Savings Goals
            goals_file = os.path.join(self.export_dir, f"{filename}_goals.csv")
            with open(goals_file, 'w', newline='', encoding='utf-8') as csvfile:
                fieldnames = ['id', 'name', 'target_amount', 'current_amount', 'target_date', 'created_at', 'updated_at']
                writer = csv.DictWriter(csvfile, fieldnames=fieldnames)

                writer.writeheader()
                for goal in SavingsGoal.query.all():
                    writer.writerow({
                        'id': goal.id,
                        'name': goal.name,
                        'target_amount': goal.target_amount,
                        'current_amount': goal.current_amount,
                        'target_date': goal.target_date.isoformat() if goal.target_date else '',
                        'created_at': goal.created_at.isoformat() if goal.created_at else '',
                        'updated_at': goal.updated_at.isoformat() if goal.updated_at else ''
                    })

            export_info['files_created'].append(goals_file)
            current_app.logger.info(f"Exported {SavingsGoal.query.count()} savings goals to {goals_file}")

        except Exception as e:
            export_info['success'] = False
            export_info['errors'].append(str(e))
            current_app.logger.error(f"Export failed: {str(e)}")

        return export_info

    def import_from_csv(self, file_path, data_type='auto'):
        """
        Import data from CSV file

        Args:
            file_path: Path to CSV file
            data_type: Type of data ('budget', 'expenses', 'goals', or 'auto')

        Returns:
            dict: Import results with success status and statistics
        """
        import_info = {
            'success': True,
            'records_imported': 0,
            'errors': [],
            'warnings': []
        }

        try:
            with open(file_path, 'r', encoding='utf-8') as csvfile:
                # Read header to determine data type if auto
                sample = csvfile.read(1024)
                csvfile.seek(0)
                sniffer = csv.Sniffer()
                delimiter = sniffer.sniff(sample).delimiter

                reader = csv.DictReader(csvfile, delimiter=delimiter)

                if not reader.fieldnames:
                    raise ValueError("CSV file has no headers")

                # Determine data type if auto
                if data_type == 'auto':
                    data_type = self._detect_data_type(reader.fieldnames)

                # Import based on data type
                if data_type == 'budget':
                    import_info.update(self._import_budget_data(reader))
                elif data_type == 'expenses':
                    import_info.update(self._import_expense_data(reader))
                elif data_type == 'goals':
                    import_info.update(self._import_goals_data(reader))
                else:
                    raise ValueError(f"Unknown data type: {data_type}")

        except Exception as e:
            import_info['success'] = False
            import_info['errors'].append(str(e))

        return import_info

    def _detect_data_type(self, fieldnames):
        """Detect the type of data based on CSV headers"""
        budget_fields = {'month_year', 'income', 'budget_method'}
        expense_fields = {'category', 'subcategory', 'amount', 'budget_entry_id'}
        goal_fields = {'name', 'target_amount', 'current_amount'}

        if budget_fields.issubset(set(fieldnames)):
            return 'budget'
        elif expense_fields.issubset(set(fieldnames)):
            return 'expenses'
        elif goal_fields.issubset(set(fieldnames)):
            return 'goals'
        else:
            return 'unknown'

    def _import_budget_data(self, reader):
        """Import budget entry data"""
        imported = 0
        for row in reader:
            try:
                # Parse month_year
                month_year_str = row.get('month_year', '').strip()
                if month_year_str:
                    month_year = datetime.fromisoformat(month_year_str).date()
                else:
                    continue  # Skip rows without month_year

                # Check if entry already exists
                existing = BudgetEntry.query.filter_by(month_year=month_year).first()
                if existing:
                    continue  # Skip duplicates

                # Create new budget entry
                budget_entry = BudgetEntry(
                    month_year=month_year,
                    income=float(row.get('income', 0) or 0),
                    budget_method=row.get('budget_method', '50-30-20 Rule')
                )

                db.session.add(budget_entry)
                imported += 1

            except Exception as e:
                return {'records_imported': imported, 'errors': [f"Error importing row: {str(e)}"]}

        db.session.commit()
        return {'records_imported': imported, 'errors': []}

    def _import_expense_data(self, reader):
        """Import expense data"""
        imported = 0
        for row in reader:
            try:
                budget_entry_id = int(row.get('budget_entry_id', 0))
                budget_entry = BudgetEntry.query.get(budget_entry_id)

                if not budget_entry:
                    continue  # Skip if budget entry doesn't exist

                expense = Expense(
                    budget_entry_id=budget_entry_id,
                    category=row.get('category', ''),
                    subcategory=row.get('subcategory', ''),
                    amount=float(row.get('amount', 0) or 0),
                    description=row.get('description', '')
                )

                db.session.add(expense)
                imported += 1

            except Exception as e:
                return {'records_imported': imported, 'errors': [f"Error importing row: {str(e)}"]}

        db.session.commit()
        return {'records_imported': imported, 'errors': []}

    def _import_goals_data(self, reader):
        """Import savings goals data"""
        imported = 0
        for row in reader:
            try:
                # Parse target_date if provided
                target_date_str = row.get('target_date', '').strip()
                target_date = None
                if target_date_str:
                    target_date = datetime.fromisoformat(target_date_str).date()

                goal = SavingsGoal(
                    name=row.get('name', ''),
                    target_amount=float(row.get('target_amount', 0) or 0),
                    current_amount=float(row.get('current_amount', 0) or 0),
                    target_date=target_date
                )

                db.session.add(goal)
                imported += 1

            except Exception as e:
                return {'records_imported': imported, 'errors': [f"Error importing row: {str(e)}"]}

        db.session.commit()
        return {'records_imported': imported, 'errors': []}

    def create_backup(self, backup_name=None):
        """
        Create a complete backup of the database

        Returns:
            dict: Backup information including file path and size
        """
        if not backup_name:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            backup_name = f"backup_{timestamp}.db"

        backup_path = os.path.join(self.backup_dir, backup_name)

        try:
            # Create backup by copying the database file
            import shutil
            db_path = current_app.config['SQLALCHEMY_DATABASE_URI'].replace('sqlite:///', '')
            shutil.copy2(db_path, backup_path)

            # Get file size
            file_size = os.path.getsize(backup_path)

            return {
                'success': True,
                'backup_path': backup_path,
                'file_size': file_size,
                'created_at': datetime.now().isoformat()
            }

        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }

    def restore_from_backup(self, backup_path):
        """
        Restore database from backup file

        Args:
            backup_path: Path to backup file

        Returns:
            dict: Restoration status
        """
        try:
            import shutil

            # Validate backup file exists
            if not os.path.exists(backup_path):
                return {
                    'success': False,
                    'error': 'Backup file not found'
                }

            # Confirm it's a valid database file
            if not backup_path.endswith('.db'):
                return {
                    'success': False,
                    'error': 'Invalid backup file format'
                }

            # Get current database path
            db_path = current_app.config['SQLALCHEMY_DATABASE_URI'].replace('sqlite:///', '')

            # Create backup of current database before restore
            current_backup = f"pre_restore_{datetime.now().strftime('%Y%m%d_%H%M%S')}.db"
            current_backup_path = os.path.join(self.backup_dir, current_backup)
            shutil.copy2(db_path, current_backup_path)

            # Restore from backup
            shutil.copy2(backup_path, db_path)

            return {
                'success': True,
                'message': 'Database restored successfully',
                'current_backup': current_backup_path
            }

        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }

    def generate_financial_report(self, format='csv', date_range=None):
        """
        Generate a comprehensive financial report

        Args:
            format: Report format ('csv', 'json')
            date_range: Optional date range for the report

        Returns:
            dict: Report generation status and file path
        """
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"financial_report_{timestamp}"

        if format.lower() == 'json':
            return self._generate_json_report(filename, date_range)
        else:
            return self._generate_csv_report(filename, date_range)

    def _generate_csv_report(self, filename, date_range=None):
        """Generate CSV format report"""
        report_file = os.path.join(self.export_dir, f"{filename}.csv")

        try:
            with open(report_file, 'w', newline='', encoding='utf-8') as csvfile:
                writer = csv.writer(csvfile)

                # Report header
                writer.writerow(['Budget buds Financial Report'])
                writer.writerow([f'Generated on: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}'])
                writer.writerow([])

                # Summary statistics
                writer.writerow(['SUMMARY STATISTICS'])
                writer.writerow(['Metric', 'Value'])

                total_income = sum(float(entry.income) for entry in BudgetEntry.query.all())
                total_expenses = sum(float(exp.amount) for exp in Expense.query.all())
                total_savings = total_income - total_expenses

                writer.writerow(['Total Income', f'₹{total_income:,.2f}'])
                writer.writerow(['Total Expenses', f'₹{total_expenses:,.2f}'])
                writer.writerow(['Total Savings', f'₹{total_savings:,.2f}'])
                writer.writerow(['Savings Rate', f'{(total_savings/total_income*100):.1f}%' if total_income > 0 else 'N/A'])
                writer.writerow([])

                # Monthly breakdown
                writer.writerow(['MONTHLY BREAKDOWN'])
                writer.writerow(['Month', 'Budget Method', 'Income', 'Expenses', 'Savings', 'Savings Rate'])

                for entry in BudgetEntry.query.order_by(BudgetEntry.month_year).all():
                    expenses = Expense.query.filter_by(budget_entry_id=entry.id).all()
                    month_expenses = sum(float(exp.amount) for exp in expenses)
                    month_savings = entry.income - month_expenses
                    savings_rate = (month_savings / entry.income * 100) if entry.income > 0 else 0

                    writer.writerow([
                        entry.month_year.strftime('%Y-%m'),
                        entry.budget_method,
                        f'₹{entry.income:,.2f}',
                        f'₹{month_expenses:,.2f}',
                        f'₹{month_savings:,.2f}',
                        f'{savings_rate:.1f}%'
                    ])

            return {
                'success': True,
                'report_path': report_file,
                'format': 'csv'
            }

        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }

    def _generate_json_report(self, filename, date_range=None):
        """Generate JSON format report"""
        report_file = os.path.join(self.export_dir, f"{filename}.json")

        try:
            # Collect all data
            report_data = {
                'metadata': {
                    'generated_at': datetime.now().isoformat(),
                    'report_type': 'comprehensive_financial_report',
                    'version': '1.0'
                },
                'summary': {
                    'total_income': sum(float(entry.income) for entry in BudgetEntry.query.all()),
                    'total_expenses': sum(float(exp.amount) for exp in Expense.query.all()),
                    'total_savings_goals': len(SavingsGoal.query.all()),
                    'completed_goals': len([g for g in SavingsGoal.query.all() if g.is_completed])
                },
                'budget_entries': [],
                'expenses': [],
                'savings_goals': []
            }

            # Add budget entries
            for entry in BudgetEntry.query.all():
                report_data['budget_entries'].append({
                    'month_year': entry.month_year.isoformat(),
                    'income': entry.income,
                    'budget_method': entry.budget_method,
                    'expenses_count': len(entry.expenses)
                })

            # Add expenses
            for expense in Expense.query.all():
                report_data['expenses'].append({
                    'category': expense.category,
                    'subcategory': expense.subcategory,
                    'amount': expense.amount,
                    'description': expense.description,
                    'date': expense.created_at.isoformat() if expense.created_at else None
                })

            # Add savings goals
            for goal in SavingsGoal.query.all():
                report_data['savings_goals'].append({
                    'name': goal.name,
                    'target_amount': goal.target_amount,
                    'current_amount': goal.current_amount,
                    'progress_percentage': goal.progress_percentage,
                    'is_completed': goal.is_completed,
                    'target_date': goal.target_date.isoformat() if goal.target_date else None
                })

            # Write JSON file
            with open(report_file, 'w', encoding='utf-8') as jsonfile:
                json.dump(report_data, jsonfile, indent=2, ensure_ascii=False)

            return {
                'success': True,
                'report_path': report_file,
                'format': 'json'
            }

        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }

    def get_export_history(self):
        """Get list of previous exports and backups"""
        export_files = []
        backup_files = []

        try:
            # Get export files
            if os.path.exists(self.export_dir):
                for file in os.listdir(self.export_dir):
                    if file.endswith(('.csv', '.json', '.pdf')):
                        file_path = os.path.join(self.export_dir, file)
                        export_files.append({
                            'filename': file,
                            'path': file_path,
                            'size': os.path.getsize(file_path),
                            'created': datetime.fromtimestamp(os.path.getctime(file_path)),
                            'type': 'export'
                        })

            # Get backup files
            if os.path.exists(self.backup_dir):
                for file in os.listdir(self.backup_dir):
                    if file.endswith('.db'):
                        file_path = os.path.join(self.backup_dir, file)
                        backup_files.append({
                            'filename': file,
                            'path': file_path,
                            'size': os.path.getsize(file_path),
                            'created': datetime.fromtimestamp(os.path.getctime(file_path)),
                            'type': 'backup'
                        })

        except Exception as e:
            current_app.logger.error(f"Error getting export history: {str(e)}")

        return {
            'exports': sorted(export_files, key=lambda x: x['created'], reverse=True),
            'backups': sorted(backup_files, key=lambda x: x['created'], reverse=True)
        }

    def generate_expense_report_pdf(self, filename=None):
        """
        Generate a comprehensive expense report in PDF format

        Args:
            filename: Optional filename for the PDF

        Returns:
            dict: PDF generation status and file path
        """
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"expense_report_{timestamp}.pdf"

        pdf_path = os.path.join(self.export_dir, filename)

        try:
            # Ensure export directory exists
            os.makedirs(self.export_dir, exist_ok=True)

            # Create PDF document
            doc = SimpleDocTemplate(pdf_path, pagesize=A4)
            styles = getSampleStyleSheet()
            story = []

            # Custom styles
            title_style = ParagraphStyle(
                'CustomTitle',
                parent=styles['Heading1'],
                fontSize=24,
                spaceAfter=30,
                alignment=TA_CENTER
            )

            heading_style = ParagraphStyle(
                'CustomHeading',
                parent=styles['Heading2'],
                fontSize=16,
                spaceAfter=12,
                textColor=colors.darkblue
            )

            normal_style = styles['Normal']

            # Title
            title = Paragraph("Budget buds<br/>Expense Report", title_style)
            story.append(title)
            story.append(Spacer(1, 0.5 * inch))

            # Report metadata
            current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            metadata = Paragraph(f"<b>Generated on:</b> {current_time}", normal_style)
            story.append(metadata)
            story.append(Spacer(1, 0.3 * inch))

            # Summary section
            story.append(Paragraph("Executive Summary", heading_style))

            # Calculate summary statistics
            budget_entries = BudgetEntry.query.all()
            expenses = Expense.query.all()

            if not budget_entries and not expenses:
                return {
                    'success': False,
                    'error': 'No financial data found. Please add some income and expense data first.'
                }

            total_income = sum(float(entry.income) for entry in budget_entries)
            total_expenses = sum(float(exp.amount) for exp in expenses)
            total_savings = total_income - total_expenses

            summary_data = [
                ['Metric', 'Amount (₹)', 'Percentage'],
                ['Total Income', f'{total_income:,.2f}', '100.0%'],
                ['Total Expenses', f'{total_expenses:,.2f}', f'{(total_expenses/total_income*100):.1f}%' if total_income > 0 else 'N/A'],
                ['Total Savings', f'{total_savings:,.2f}', f'{(total_savings/total_income*100):.1f}%' if total_income > 0 else 'N/A']
            ]

            summary_table = Table(summary_data)
            summary_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 14),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                ('GRID', (0, 0), (-1, -1), 1, colors.black)
            ]))

            story.append(summary_table)
            story.append(Spacer(1, 0.5 * inch))

            # Monthly breakdown
            story.append(Paragraph("Monthly Breakdown", heading_style))

            # Get monthly data
            monthly_data = []
            monthly_data.append(['Month', 'Budget Method', 'Income (₹)', 'Expenses (₹)', 'Savings (₹)', 'Savings Rate'])

            for entry in BudgetEntry.query.order_by(BudgetEntry.month_year).all():
                expenses = Expense.query.filter_by(budget_entry_id=entry.id).all()
                month_expenses = sum(float(exp.amount) for exp in expenses)
                month_savings = entry.income - month_expenses
                savings_rate = (month_savings / entry.income * 100) if entry.income > 0 else 0

                monthly_data.append([
                    entry.month_year.strftime('%B %Y'),
                    entry.budget_method,
                    f'{entry.income:.2f}',
                    f'{month_expenses:.2f}',
                    f'{month_savings:.2f}',
                    f'{savings_rate:.1f}%'
                ])

            monthly_table = Table(monthly_data)
            monthly_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 12),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.white),
                ('GRID', (0, 0), (-1, -1), 1, colors.black)
            ]))

            story.append(monthly_table)
            story.append(PageBreak())

            # Expense categories breakdown
            story.append(Paragraph("Expense Categories Breakdown", heading_style))

            # Calculate category totals
            category_totals = {}
            for expense in Expense.query.all():
                category = expense.category
                if category not in category_totals:
                    category_totals[category] = 0
                category_totals[category] += float(expense.amount)

            category_data = [['Category', 'Total Amount (₹)', 'Percentage']]
            for category, amount in sorted(category_totals.items(), key=lambda x: x[1], reverse=True):
                percentage = (amount / total_expenses * 100) if total_expenses > 0 else 0
                category_data.append([category, f'{amount:.2f}', f'{percentage:.1f}%'])

            category_table = Table(category_data)
            category_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 12),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.white),
                ('GRID', (0, 0), (-1, -1), 1, colors.black)
            ]))

            story.append(category_table)
            story.append(Spacer(1, 0.5 * inch))

            # Detailed expense list (last page)
            story.append(Paragraph("Detailed Expense List", heading_style))

            # Get all expenses with budget entry info
            expense_details = []
            expense_details.append(['Date', 'Month', 'Category', 'Subcategory', 'Amount (₹)', 'Description'])

            for entry in BudgetEntry.query.all():
                for expense in Expense.query.filter_by(budget_entry_id=entry.id).all():
                    expense_details.append([
                        expense.created_at.strftime('%Y-%m-%d') if expense.created_at else 'N/A',
                        entry.month_year.strftime('%B %Y'),
                        expense.category,
                        expense.subcategory,
                        f'{expense.amount:.2f}',
                        expense.description or ''
                    ])

            # Split into multiple tables if too many rows
            max_rows_per_table = 25
            for i in range(0, len(expense_details), max_rows_per_table):
                chunk = [expense_details[0]] + expense_details[i+1:i+max_rows_per_table+1]  # Include header

                detail_table = Table(chunk)
                detail_table.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                    ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                    ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                    ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                    ('FONTSIZE', (0, 0), (-1, 0), 10),
                    ('BOTTOMPADDING', (0, 0), (-1, 0), 8),
                    ('BACKGROUND', (0, 1), (-1, -1), colors.white),
                    ('GRID', (0, 0), (-1, -1), 1, colors.black),
                    ('FONTSIZE', (0, 1), (-1, -1), 8)
                ]))

                story.append(detail_table)
                if i + max_rows_per_table < len(expense_details):
                    story.append(PageBreak())

            # Build PDF
            doc.build(story)

            # Verify file was created and get size
            if os.path.exists(pdf_path):
                file_size = os.path.getsize(pdf_path)
                print(f"PDF generated successfully: {pdf_path} ({file_size} bytes)")

                return {
                    'success': True,
                    'pdf_path': pdf_path,
                    'filename': filename,
                    'format': 'pdf'
                }
            else:
                error_msg = "PDF file was not created"
                print(f"PDF creation failed: {error_msg}")
                return {
                    'success': False,
                    'error': error_msg
                }

        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }