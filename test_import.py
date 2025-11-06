import sys
sys.path.insert(0, 'd:/Budget buds')

print("Testing basic imports...")
try:
    import os
    print("✅ os imported successfully")
except Exception as e:
    print(f"❌ os error: {e}")

try:
    import datetime
    print("✅ datetime imported successfully")
except Exception as e:
    print(f"❌ datetime error: {e}")

print("\nTesting database models...")
try:
    from database.clean_models import db
    print("✅ Database models imported successfully")
except Exception as e:
    print(f"❌ Database models error: {e}")
    import traceback
    traceback.print_exc()