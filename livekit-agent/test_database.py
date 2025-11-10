"""Test database connectivity and operations for Bluewizard Livekit Agent."""

import sys
from database import db_manager

def test_database():
    """Test database connection and queries."""
    print("=" * 50)
    print("Testing Database Connectivity")
    print("=" * 50)

    # Test 1: Database connection
    print("\n[Test 1: Database Connection]")
    try:
        conn = db_manager.get_connection()
        print("  [OK] Database connection successful")
        conn.close()
    except Exception as e:
        print(f"  [ERROR] Database connection failed: {e}")
        print("\n  NOTE: This is expected if PostgreSQL is not running.")
        print("  To set up the database:")
        print("    1. Start PostgreSQL")
        print("    2. Run: cd ../database-schema && ./setup_database.sh")
        print("         (or setup_database.ps1 on Windows)")
        return False

    # Test 2: Query company by phone number
    print("\n[Test 2: Query Company by Phone]")
    try:
        # This will return None if no data exists, which is fine for testing
        result = db_manager.get_company_by_phone("+1234567890")
        if result:
            print(f"  [OK] Found company: {result.get('company_name')}")
        else:
            print("  [INFO] No company found for test phone number")
            print("  [OK] Query executed successfully (no data)")
    except Exception as e:
        print(f"  [ERROR] Query failed: {e}")
        return False

    # Test 3: Query individual by phone number
    print("\n[Test 3: Query Individual by Phone]")
    try:
        result = db_manager.get_individual_by_phone("+1234567890")
        if result:
            print(f"  [OK] Found individual: {result.get('full_name')}")
        else:
            print("  [INFO] No individual found for test phone number")
            print("  [OK] Query executed successfully (no data)")
    except Exception as e:
        print(f"  [ERROR] Query failed: {e}")
        return False

    # Test 4: Get plumber info (tries both company and individual)
    print("\n[Test 4: Get Plumber Info]")
    try:
        result = db_manager.get_plumber_info("+1234567890")
        if result:
            plumber_type = result.get('plumber_type')
            name = result.get('company_name')
            print(f"  [OK] Found {plumber_type}: {name}")
        else:
            print("  [INFO] No plumber found for test phone number")
            print("  [OK] Query executed successfully (no data)")
    except Exception as e:
        print(f"  [ERROR] Query failed: {e}")
        return False

    print("\n" + "=" * 50)
    print("Database Test: PASSED")
    print("=" * 50)
    print("\nNOTE: To populate test data, you can:")
    print("  1. Use Django admin after backend is set up")
    print("  2. Insert test data via SQL")
    print("  3. Use the API endpoints once created")
    return True

if __name__ == "__main__":
    success = test_database()
    sys.exit(0 if success else 1)
