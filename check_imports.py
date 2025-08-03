#!/usr/bin/env python3
"""
Check if all required packages are installed
"""

import sys

def check_import(package_name, import_name=None):
    """Check if a package can be imported"""
    if import_name is None:
        import_name = package_name
    
    try:
        __import__(import_name)
        print(f"✅ {package_name} - OK")
        return True
    except ImportError as e:
        print(f"❌ {package_name} - MISSING")
        print(f"   Error: {e}")
        return False

def main():
    """Check all required imports"""
    print("🔍 Checking Required Packages")
    print("=" * 35)
    
    packages = [
        ("python-telegram-bot", "telegram"),
        ("aiohttp", "aiohttp"),
        ("python-dotenv", "dotenv"),
    ]
    
    all_good = True
    
    for package_name, import_name in packages:
        if not check_import(package_name, import_name):
            all_good = False
    
    print("\n" + "=" * 35)
    
    if all_good:
        print("🎉 All packages are installed correctly!")
        print("✅ You can run the bot with: python run_bot.py")
    else:
        print("❌ Some packages are missing")
        print("📦 Run: python install_packages.py")
        print("💡 Or manually install: pip install python-telegram-bot aiohttp python-dotenv")
    
    print("\n📝 Note: VS Code import warnings are normal and won't affect the bot")

if __name__ == "__main__":
    main()
