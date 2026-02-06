import sys
import os

def test_imports():
    try:
        from icloud_manager import ICloudManager
        print("✅ ICloudManager imported successfully")
    except ImportError as e:
        print(f"❌ ICloudManager import failed: {e}")
        return False

    try:
        from ai_engine import AIEngine
        print("✅ AIEngine imported successfully")
    except ImportError as e:
        print(f"❌ AIEngine import failed: {e}")
        return False

    try:
        from gui_main import HackerAssistantGUI
        print("✅ HackerAssistantGUI imported successfully")
    except ImportError as e:
        print(f"❌ HackerAssistantGUI import failed: {e}")
        return False

    return True

def test_initialization():
    print("\nTesting module initialization (stubs/no-service mode)...")
    try:
        from ai_engine import AIEngine
        ai = AIEngine()
        print("✅ AIEngine initialized (voice engines might show warnings but it should not crash)")
    except Exception as e:
        print(f"❌ AIEngine initialization failed: {e}")

    try:
        from icloud_manager import ICloudManager
        icloud = ICloudManager("test@example.com", "password")
        print("✅ ICloudManager initialized")
    except Exception as e:
        print(f"❌ ICloudManager initialization failed: {e}")

if __name__ == "__main__":
    if test_imports():
        test_initialization()
    else:
        sys.exit(1)
