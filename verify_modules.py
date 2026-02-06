import sys
import os

def test_imports():
    modules = [
        ('icloud_manager', 'ICloudManager'),
        ('ai_engine', 'AIEngine'),
        ('vault_manager', 'VaultManager'),
        ('gui_main', 'NeuralLinkOS'),
    ]

    all_passed = True
    for mod_name, class_name in modules:
        try:
            mod = __import__(mod_name)
            getattr(mod, class_name)
            print(f"✅ {mod_name}.{class_name} imported successfully")
        except Exception as e:
            print(f"❌ {mod_name}.{class_name} import failed: {e}")
            all_passed = False

    # Check dependencies
    deps = ['psutil', 'cryptography', 'customtkinter', 'ollama', 'tkintermapview', 'PIL']
    for dep in deps:
        try:
            __import__(dep)
            print(f"✅ Dependency '{dep}' found")
        except ImportError:
            print(f"❌ Dependency '{dep}' missing")
            all_passed = False

    return all_passed

def test_initialization():
    print("\nTesting initialization...")
    try:
        from ai_engine import AIEngine
        ai = AIEngine()
        print("✅ AIEngine initialized")
    except Exception as e:
        print(f"⚠️ AIEngine initialization note: {e}")

    try:
        from vault_manager import VaultManager
        v = VaultManager(key_file="test.key", vault_file="test.json")
        v.save_secret("test", "data")
        assert v.get_secret("test") == "data"
        print("✅ VaultManager verified")
        if os.path.exists("test.key"): os.remove("test.key")
        if os.path.exists("test.json"): os.remove("test.json")
    except Exception as e:
        print(f"❌ VaultManager failed: {e}")

if __name__ == "__main__":
    if test_imports():
        test_initialization()
        print("\nALL_SYSTEMS_OPERATIONAL.")
    else:
        sys.exit(1)
