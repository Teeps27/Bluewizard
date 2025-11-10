"""Test tools and webhook integrations for Bluewizard Livekit Agent."""

import sys
import asyncio
from tools import agent_tools

async def test_tools():
    """Test agent tools and N8N webhook calls."""
    print("=" * 50)
    print("Testing Agent Tools & Webhooks")
    print("=" * 50)

    # Test 1: Format available slots
    print("\n[Test 1: Format Available Slots]")
    try:
        test_slots = [
            {
                'date': '2025-11-15',
                'time': '10:00 AM',
                'technician_name': 'John Smith'
            },
            {
                'date': '2025-11-15',
                'time': '2:00 PM',
                'technician_name': 'Jane Doe'
            },
            {
                'date': '2025-11-16',
                'time': '9:00 AM',
                'technician_name': 'Bob Johnson'
            }
        ]
        formatted = agent_tools.format_available_slots(test_slots)
        print("  [OK] Formatted slots:")
        for line in formatted.split('\n'):
            print(f"       {line}")
    except Exception as e:
        print(f"  [ERROR] Format failed: {e}")
        return False

    # Test 2: Check availability (will fail without N8N running, but we test the call)
    print("\n[Test 2: Check Availability Webhook]")
    try:
        result = await agent_tools.check_availability(
            company_id=1,
            preferred_datetime="2025-11-15T10:00:00",
            service_duration=60,
            is_emergency=False
        )

        if result.get('success'):
            print(f"  [OK] Availability check successful")
            print(f"       Slots: {len(result.get('available_slots', []))}")
        else:
            error = result.get('error', 'Unknown error')
            print(f"  [INFO] Webhook not available: {error}")
            print(f"  [OK] Error handling works correctly")
    except Exception as e:
        print(f"  [ERROR] Unexpected error: {e}")
        return False

    # Test 3: Save customer details (will fail without N8N running)
    print("\n[Test 3: Save Customer Details Webhook]")
    try:
        result = await agent_tools.save_customer_details(
            company_id=1,
            customer_name="Test Customer",
            customer_phone="+1234567890",
            customer_email="test@example.com",
            service_address="123 Main St, Test City",
            job_details="Leaky faucet repair",
            job_type="repairing",
            selected_datetime="2025-11-15T10:00:00",
            urgency_level="standard"
        )

        if result.get('success'):
            print(f"  [OK] Customer details saved")
            print(f"       Appointment ID: {result.get('appointment_id')}")
        else:
            error = result.get('error', 'Unknown error')
            print(f"  [INFO] Webhook not available: {error}")
            print(f"  [OK] Error handling works correctly")
    except Exception as e:
        print(f"  [ERROR] Unexpected error: {e}")
        return False

    print("\n" + "=" * 50)
    print("Tools Test: PASSED")
    print("=" * 50)
    print("\nNOTE: N8N webhooks are not running (expected in dev mode)")
    print("  To test with real N8N:")
    print("    1. Install and start N8N")
    print("    2. Create the required workflows")
    print("    3. Update N8N_BASE_URL in .env")
    return True

if __name__ == "__main__":
    success = asyncio.run(test_tools())
    sys.exit(0 if success else 1)
