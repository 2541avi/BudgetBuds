#!/usr/bin/env python3
"""
Test script to verify PDF generation functionality
"""

import os
import sys
from datetime import datetime, date
from decimal import Decimal

# Add current directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Set up minimal Flask environment
class MockApp:
    def __init__(self):
        self.config = {
            'SQLALCHEMY_DATABASE_URI': 'sqlite:///budgetbuds.db'
        }

# Mock current_app for data_manager
import data_manager
data_manager.current_app = MockApp()

# Import after setting up mock
from data_manager import DataManager
from models_db import db, BudgetEntry, Expense, SavingsGoal

def test_pdf_generation():
    """Test PDF generation with sample data"""
    print("Testing PDF generation...")

    # Create sample data if database is empty
    try:
        # Try to create tables
        with MockApp() as app:
            db.init_app(app)

            # Create sample budget entry
            today = date.today()
            sample_entry = BudgetEntry(
                month_year=today,
                income=50000.0,
                budget_method='50-30-20 Rule'
            )

            # Create sample expenses
            sample_expenses = [
                Expense(
                    budget_entry_id=1,
                    category='Food',
                    subcategory='Groceries',
                    amount=15000.0,
                    description='Monthly groceries'
                ),
                Expense(
                    budget_entry_id=1,
                    category='Necessities',
                    subcategory='Rent',
                    amount=20000.0,
                    description='Monthly rent'
                ),
                Expense(
                    budget_entry_id=1,
                    category='Entertainment & Leisure',
                    subcategory='Entertainment',
                    amount=5000.0,
                    description='Movies and outings'
                )
            ]

            print("Sample data created successfully")

    except Exception as e:
        print(f"Error creating sample data: {e}")
        return False

    # Test PDF generation
    try:
        data_manager_instance = DataManager()
        result = data_manager_instance.generate_expense_report_pdf("test_expense_report.pdf")

        if result['success']:
            print(f"✅ PDF generated successfully: {result['filename']}")
            print(f"   File path: {result['pdf_path']}")

            # Check if file exists and get size
            if os.path.exists(result['pdf_path']):
                file_size = os.path.getsize(result['pdf_path'])
                print(f"   File size: {file_size} bytes")

                # Test export history
                history = data_manager_instance.get_export_history()
                pdf_files = [f for f in history['exports'] if f['filename'].endswith('.pdf')]

                if pdf_files:
                    print(f"✅ PDF file found in export history: {pdf_files[0]['filename']}")
                else:
                    print("❌ PDF file not found in export history")

                return True
            else:
                print("❌ PDF file was not created")
                return False
        else:
            print(f"❌ PDF generation failed: {result.get('error', 'Unknown error')}")
            return False

    except Exception as e:
        print(f"❌ Error during PDF generation test: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_pdf_generation()
    if success:
        print("\n🎉 PDF generation test completed successfully!")
    else:
        print("\n💥 PDF generation test failed!")
    sys.exit(0 if success else 1)