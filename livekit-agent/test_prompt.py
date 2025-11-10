"""Test prompt loading and formatting for Bluewizard Livekit Agent."""

import sys
from pathlib import Path

def load_prompt_template():
    """Load the agent prompt template."""
    prompt_path = Path(__file__).parent / "prompt.md"
    with open(prompt_path, 'r') as f:
        return f.read()

def format_prompt(template, plumber_info):
    """Format prompt with plumber information."""
    company_name = plumber_info.get('company_name', 'our plumbing service')
    service_areas = plumber_info.get('service_areas', 'your area')
    business_hours = plumber_info.get('business_hours') or plumber_info.get('working_hours', 'business hours')
    emergency_available = plumber_info.get('emergency_services_available', False)
    base_rate = plumber_info.get('base_service_rate', 'contact us for pricing')
    warranty_period = plumber_info.get('warranty_period', 'standard warranty')

    formatted = template.format(
        company_name=company_name,
        service_areas=service_areas,
        business_hours=business_hours,
        emergency_available="Yes" if emergency_available else "No",
        base_rate=base_rate,
        warranty_period=warranty_period
    )
    return formatted

def test_prompt():
    """Test prompt template loading and formatting."""
    print("=" * 50)
    print("Testing Prompt Loading & Formatting")
    print("=" * 50)

    # Test 1: Load prompt template
    print("\n[Test 1: Load Prompt Template]")
    try:
        template = load_prompt_template()
        if template:
            lines = template.split('\n')
            print(f"  [OK] Prompt template loaded ({len(lines)} lines)")
            print(f"       First line: {lines[0]}")
        else:
            print("  [ERROR] Prompt template is empty")
            return False
    except Exception as e:
        print(f"  [ERROR] Failed to load prompt: {e}")
        return False

    # Test 2: Check for dynamic variables
    print("\n[Test 2: Check Dynamic Variables]")
    variables = [
        '{company_name}',
        '{service_areas}',
        '{business_hours}',
        '{emergency_available}'
    ]
    found_vars = []
    for var in variables:
        if var in template:
            found_vars.append(var)

    if len(found_vars) == len(variables):
        print(f"  [OK] All dynamic variables found: {len(found_vars)}")
        for var in found_vars:
            print(f"       - {var}")
    else:
        print(f"  [WARN] Only {len(found_vars)}/{len(variables)} variables found")

    # Test 3: Format prompt with test data
    print("\n[Test 3: Format Prompt with Test Data]")
    try:
        test_plumber_info = {
            'company_name': 'Test Plumbing Co.',
            'service_areas': 'Downtown, Suburbs, East Side',
            'business_hours': 'Monday-Friday 8:00 AM - 6:00 PM',
            'working_hours': 'Monday-Friday 8:00 AM - 6:00 PM',
            'emergency_services_available': True,
            'base_service_rate': '$95/hour',
            'warranty_period': '1 year'
        }

        formatted = format_prompt(template, test_plumber_info)

        # Check that variables were replaced
        if '{company_name}' not in formatted:
            print("  [OK] Prompt formatted successfully")

            # Show a snippet
            lines = formatted.split('\n')
            print(f"       Total length: {len(formatted)} characters")
            print(f"       Sample (first 200 chars):")
            print(f"       {formatted[:200]}...")

            # Verify company name appears
            if 'Test Plumbing Co.' in formatted:
                print(f"       [OK] Company name inserted correctly")
            else:
                print(f"       [WARN] Company name not found in output")

        else:
            print("  [ERROR] Template variables not replaced")
            return False

    except Exception as e:
        print(f"  [ERROR] Failed to format prompt: {e}")
        return False

    # Test 4: Test with individual (no company)
    print("\n[Test 4: Format Prompt for Individual]")
    try:
        individual_info = {
            'full_name': 'John Smith',
            'business_name': 'John\'s Plumbing',
            'service_areas': 'North District',
            'working_hours': 'Monday-Saturday 9:00 AM - 5:00 PM',
            'emergency_available': False,
            'base_rate': '$85/hour',
            'warranty_period': '6 months'
        }

        # Set company_name from business_name or full_name
        individual_info['company_name'] = individual_info.get('business_name') or individual_info.get('full_name')

        formatted_individual = format_prompt(template, individual_info)

        if "John's Plumbing" in formatted_individual or "John Smith" in formatted_individual:
            print("  [OK] Individual prompt formatted correctly")
        else:
            print("  [WARN] Individual name not found in output")

    except Exception as e:
        print(f"  [ERROR] Failed to format individual prompt: {e}")
        return False

    print("\n" + "=" * 50)
    print("Prompt Test: PASSED")
    print("=" * 50)
    return True

if __name__ == "__main__":
    success = test_prompt()
    sys.exit(0 if success else 1)
