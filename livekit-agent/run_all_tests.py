"""Run all tests for Bluewizard Livekit Agent."""

import sys
import subprocess
from datetime import datetime

def run_test(test_name, test_file):
    """Run a single test and return the result."""
    print(f"\n{'='*60}")
    print(f"Running: {test_name}")
    print(f"{'='*60}")

    try:
        result = subprocess.run(
            [sys.executable, test_file],
            capture_output=True,
            text=True,
            timeout=30
        )

        # Print output
        if result.stdout:
            print(result.stdout)

        if result.stderr and result.returncode != 0:
            print("STDERR:", result.stderr)

        return result.returncode == 0

    except subprocess.TimeoutExpired:
        print(f"[ERROR] Test timed out after 30 seconds")
        return False
    except Exception as e:
        print(f"[ERROR] Test failed: {e}")
        return False

def main():
    """Run all tests and generate a report."""
    print("="*60)
    print("BLUEWIZARD LIVEKIT AGENT - TEST SUITE")
    print("="*60)
    print(f"Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

    tests = [
        ("Configuration Loading", "test_config.py"),
        ("Database Connectivity", "test_database.py"),
        ("Agent Tools & Webhooks", "test_tools.py"),
        ("Prompt Loading & Formatting", "test_prompt.py"),
        ("S3 Storage Module", "test_storage.py"),
    ]

    results = {}

    for test_name, test_file in tests:
        passed = run_test(test_name, test_file)
        results[test_name] = passed

    # Print summary
    print("\n" + "="*60)
    print("TEST SUMMARY")
    print("="*60)

    passed_count = sum(1 for v in results.values() if v)
    total_count = len(results)

    for test_name, passed in results.items():
        status = "[PASS]" if passed else "[FAIL]"
        print(f"{status} {test_name}")

    print("\n" + "-"*60)
    print(f"Results: {passed_count}/{total_count} tests passed")
    print(f"Success Rate: {(passed_count/total_count)*100:.1f}%")
    print("-"*60)

    print(f"\nCompleted at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

    # Additional notes
    print("\n" + "="*60)
    print("NOTES")
    print("="*60)
    print("- Database test requires PostgreSQL to be running")
    print("- N8N webhook tests require N8N server")
    print("- S3 tests require AWS credentials")
    print("- Livekit agent requires Livekit Cloud setup")
    print("\nFor production deployment:")
    print("1. Set up PostgreSQL database (see ../database-schema/)")
    print("2. Configure N8N workflows (see ../n8n-workflows/)")
    print("3. Set up Twilio SIP trunk")
    print("4. Configure Livekit Cloud")
    print("5. Update .env with real credentials")
    print("="*60)

    # Exit with appropriate code
    if passed_count == total_count:
        print("\nAll tests PASSED!")
        return 0
    else:
        print(f"\nSome tests FAILED ({total_count - passed_count} failures)")
        return 1

if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)
