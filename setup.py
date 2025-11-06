#!/usr/bin/env python3
"""
Setup script for Budget buds
Initializes the database and creates necessary directories
"""

import os
import sys
from database.models import init_database

def setup_application():
    """Set up the Budget buds application"""

    print("🚀 Setting up Budget buds...")
    print("=" * 50)

    # Check if we're in the right directory
    if not os.path.exists('app.py'):
        print("❌ Error: app.py not found. Please run this script from the Budget buds directory.")
        sys.exit(1)

    # Initialize database
    print("📊 Initializing database...")
    if init_database():
        print("✅ Database initialized successfully!")
    else:
        print("❌ Database initialization failed!")
        sys.exit(1)

    # Create necessary directories
    directories = ['static', 'templates', 'database', 'models', 'routes', 'utils']
    for directory in directories:
        os.makedirs(directory, exist_ok=True)
        print(f"📁 Directory '{directory}' ready")

    # Check for required files
    required_files = ['requirements.txt', 'app.py']
    for file in required_files:
        if os.path.exists(file):
            print(f"✅ {file} found")
        else:
            print(f"❌ {file} missing")

    print("=" * 50)
    print("🎉 Setup completed successfully!")
    print("\n📋 Next steps:")
    print("1. Install dependencies: pip install -r requirements.txt")
    print("2. Run the application: python app.py")
    print("3. Open your browser and go to: http://127.0.0.1:5000")
    print("\n💡 Default credentials: No authentication required for local use")
    print("🔧 Customize settings in app.py if needed")

if __name__ == "__main__":
    setup_application()