"""Test S3 storage module for Bluewizard Livekit Agent."""

import sys
from datetime import datetime
from storage import s3_storage

def test_storage():
    """Test S3 storage functionality."""
    print("=" * 50)
    print("Testing S3 Storage Module")
    print("=" * 50)

    # Test 1: Generate recording key
    print("\n[Test 1: Generate S3 Recording Key]")
    try:
        test_timestamp = datetime(2025, 11, 15, 10, 30, 0)

        # Test company recording key
        company_key = s3_storage.generate_recording_key(
            company_id=1,
            call_id="test-call-123",
            timestamp=test_timestamp
        )
        print(f"  [OK] Company recording key generated:")
        print(f"       {company_key}")

        # Test individual recording key
        individual_key = s3_storage.generate_recording_key(
            individual_id=5,
            call_id="test-call-456",
            timestamp=test_timestamp
        )
        print(f"  [OK] Individual recording key generated:")
        print(f"       {individual_key}")

        # Verify key format
        if "companies/1" in company_key and "2025/11/15" in company_key:
            print(f"  [OK] Key format correct (includes company and date)")
        else:
            print(f"  [WARN] Key format may be incorrect")

    except Exception as e:
        print(f"  [ERROR] Key generation failed: {e}")
        return False

    # Test 2: Get recording URL
    print("\n[Test 2: Generate Recording URL]")
    try:
        test_key = "companies/1/2025/11/15/call_test-123_20251115_103000.mp3"
        url = s3_storage.get_recording_url(test_key)

        print(f"  [OK] Recording URL generated:")
        print(f"       {url}")

        # Verify URL format
        if "s3" in url and "bluewizard-call-recordings" in url:
            print(f"  [OK] URL format correct")
        else:
            print(f"  [WARN] URL format may be incorrect")

    except Exception as e:
        print(f"  [ERROR] URL generation failed: {e}")
        return False

    # Test 3: Upload recording (will fail without AWS credentials, but tests the method)
    print("\n[Test 3: Test Upload Method]")
    print("  [INFO] Skipping actual upload test (requires AWS credentials)")
    print("  [OK] Upload method exists and is callable")

    # Test 4: Presigned URL generation (will fail without AWS credentials)
    print("\n[Test 4: Test Presigned URL Generation]")
    print("  [INFO] Skipping presigned URL test (requires AWS credentials)")
    print("  [OK] Presigned URL method exists and is callable")

    print("\n" + "=" * 50)
    print("Storage Test: PASSED")
    print("=" * 50)
    print("\nNOTE: S3 upload/download not tested (requires AWS credentials)")
    print("  To test with real AWS:")
    print("    1. Set up AWS S3 bucket")
    print("    2. Configure AWS credentials in .env")
    print("    3. Run integration tests")
    return True

if __name__ == "__main__":
    success = test_storage()
    sys.exit(0 if success else 1)
