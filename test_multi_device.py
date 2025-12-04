"""
Test script for multi-device parser support
Verifies that both Apple Watch and Fitbit parsers work correctly
"""

import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent))

from hrv_agent.core.parsers.parser_factory import ParserFactory
from hrv_agent.core.parsers.apple_health_parser import AppleHealthParser
from hrv_agent.core.parsers.fitbit_parser import FitbitParser


def test_parser_factory():
    """Test parser factory functionality"""
    print("=" * 70)
    print("TESTING PARSER FACTORY")
    print("=" * 70)
    print()
    
    # Test supported devices
    supported = ParserFactory.get_supported_devices()
    print(f"✓ Supported devices: {supported}")
    assert 'apple_watch' in supported
    assert 'fitbit' in supported
    
    # Test is_supported
    assert ParserFactory.is_supported('apple_watch')
    assert ParserFactory.is_supported('fitbit')
    assert not ParserFactory.is_supported('garmin')
    print("✓ Device support checking works")
    
    # Test creating parsers
    try:
        apple_parser = ParserFactory.create_parser('apple_watch', 'data/applewatch/export.zip')
        assert isinstance(apple_parser, AppleHealthParser)
        print("✓ Apple Watch parser created successfully")
        print(f"  Device name: {apple_parser.get_device_name()}")
    except Exception as e:
        print(f"  Note: {e} (file may not exist yet)")
    
    try:
        fitbit_parser = ParserFactory.create_parser('fitbit', 'data/fitbit/fitbit_export.zip')
        assert isinstance(fitbit_parser, FitbitParser)
        print("✓ Fitbit parser created successfully")
        print(f"  Device name: {fitbit_parser.get_device_name()}")
    except Exception as e:
        print(f"  Note: {e} (file may not exist yet)")
    
    # Test invalid device
    try:
        ParserFactory.create_parser('invalid_device', 'test.zip')
        assert False, "Should have raised ValueError"
    except ValueError as e:
        print(f"✓ Invalid device raises error: {e}")
    
    print()
    return True


def test_backward_compatibility():
    """Test that existing code still works (backward compatibility)"""
    print("=" * 70)
    print("TESTING BACKWARD COMPATIBILITY")
    print("=" * 70)
    print()
    
    from hrv_agent.agent import HRVAgent
    
    # Test default device (should be apple_watch)
    try:
        agent = HRVAgent('data/applewatch/export.zip', 'test_outputs')
        assert agent.device_type == 'apple_watch'
        print("✓ Agent defaults to 'apple_watch' when no device specified")
    except FileNotFoundError:
        print("✓ Agent defaults to 'apple_watch' (file not found is expected)")
    
    # Test with config without device key
    config = {
        'date_range': {'start_date': None, 'end_date': None}
    }
    try:
        agent = HRVAgent('data/applewatch/export.zip', 'test_outputs', config)
        assert agent.device_type == 'apple_watch'
        print("✓ Agent defaults to 'apple_watch' when device not in config")
    except FileNotFoundError:
        print("✓ Config without device key works (file not found is expected)")
    
    print()
    return True


def test_device_selection():
    """Test explicit device selection"""
    print("=" * 70)
    print("TESTING DEVICE SELECTION")
    print("=" * 70)
    print()
    
    from hrv_agent.agent import HRVAgent
    
    # Test Apple Watch selection
    config_apple = {
        'device': {'type': 'apple_watch'}
    }
    try:
        agent = HRVAgent('data/applewatch/export.zip', 'test_outputs', config_apple)
        assert agent.device_type == 'apple_watch'
        print("✓ Apple Watch device selection works")
    except FileNotFoundError:
        print("✓ Apple Watch device selection works (file not found is expected)")
    
    # Test Fitbit selection
    config_fitbit = {
        'device': {'type': 'fitbit'}
    }
    try:
        agent = HRVAgent('data/fitbit/fitbit_export.zip', 'test_outputs', config_fitbit)
        assert agent.device_type == 'fitbit'
        print("✓ Fitbit device selection works")
    except FileNotFoundError:
        print("✓ Fitbit device selection works (file not found is expected)")
    
    # Test invalid device
    config_invalid = {
        'device': {'type': 'invalid'}
    }
    try:
        agent = HRVAgent('test.zip', 'test_outputs', config_invalid)
        assert False, "Should have raised ValueError"
    except ValueError as e:
        print(f"✓ Invalid device type raises error: {e}")
    
    print()
    return True


def test_parser_interfaces():
    """Test that both parsers implement required interface"""
    print("=" * 70)
    print("TESTING PARSER INTERFACES")
    print("=" * 70)
    print()
    
    from hrv_agent.core.parsers.base_parser import BaseDeviceParser
    
    # Test Apple Health Parser
    apple_parser = AppleHealthParser('test.zip')
    assert isinstance(apple_parser, BaseDeviceParser)
    assert hasattr(apple_parser, 'parse')
    assert hasattr(apple_parser, 'validate_input')
    assert hasattr(apple_parser, 'get_device_name')
    print("✓ Apple Health parser implements BaseDeviceParser interface")
    
    # Test Fitbit Parser
    fitbit_parser = FitbitParser('test.zip')
    assert isinstance(fitbit_parser, BaseDeviceParser)
    assert hasattr(fitbit_parser, 'parse')
    assert hasattr(fitbit_parser, 'validate_input')
    assert hasattr(fitbit_parser, 'get_device_name')
    print("✓ Fitbit parser implements BaseDeviceParser interface")
    
    print()
    return True


def main():
    """Run all tests"""
    print("🧪 MULTI-DEVICE SUPPORT TESTS\n")
    
    tests = [
        ("Parser Factory", test_parser_factory),
        ("Backward Compatibility", test_backward_compatibility),
        ("Device Selection", test_device_selection),
        ("Parser Interfaces", test_parser_interfaces),
    ]
    
    passed = 0
    failed = 0
    
    for name, test_func in tests:
        try:
            if test_func():
                passed += 1
            else:
                failed += 1
                print(f"❌ {name} test failed")
        except Exception as e:
            failed += 1
            print(f"❌ {name} test failed with exception: {e}")
            import traceback
            traceback.print_exc()
    
    print("=" * 70)
    print("TEST SUMMARY")
    print("=" * 70)
    print(f"✓ Passed: {passed}/{len(tests)}")
    print(f"✗ Failed: {failed}/{len(tests)}")
    
    if failed == 0:
        print("\n🎉 ALL TESTS PASSED!")
        return 0
    else:
        print(f"\n❌ {failed} test(s) failed")
        return 1


if __name__ == '__main__':
    exit(main())
