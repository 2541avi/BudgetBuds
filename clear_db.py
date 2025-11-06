#!/usr/bin/env python3
"""
Script to clear all data from the Budget buds database
"""

from database.models import db, BudgetEntry, Expense, SavingsGoal, Investment
from app import app

def clear_database():
    """Clear all data from the database"""
    try:
        with app.app_context():
            # Drop all tables
            db.drop_all()
            print("✅ All tables dropped")

            # Recreate all tables
            db.create_all()
            print("✅ All tables recreated")

            print("🎉 Database cleared successfully!")
            print("The application is now ready with a fresh database.")

    except Exception as e:
        print(f"❌ Error clearing database: {e}")

if __name__ == "__main__":
    clear_database()