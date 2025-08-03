#!/usr/bin/env python3
"""
Install Required Packages for Cricket Bot
"""

import subprocess
import sys
import os

def install_package(package):
    """Install a package using pip"""
    try:
        print(f"📦 Installing {package}...")
        result = subprocess.run([
            sys.executable, "-m", "pip", "install", package
        ], capture_output=True, text=True, check=True)
        print(f"✅ {package} installed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to install {package}")
        print(f"Error: {e.stderr}")
        return False

def main():
    """Install all required packages"""
    print("🏏 Cricket Bot Package Installer")
    print("=" * 40)
    
    # Required packages
    packages = [
        "python-telegram-bot==20.7",
        "aiohttp==3.9.1", 
        "python-dotenv==1.0.0"
    ]
    
    success_count = 0
    
    for package in packages:
        if install_package(package):
            success_count += 1
        print()
    
    print("=" * 40)
    if success_count == len(packages):
        print("🎉 All packages installed successfully!")
        print("✅ You can now run: python run_bot.py")
    else:
        print(f"⚠️  {success_count}/{len(packages)} packages installed")
        print("❌ Some packages failed to install")
        print("💡 Try running as administrator or use --user flag")
    
    print("\n📝 If you still see import warnings in VS Code:")
    print("   1. Restart VS Code")
    print("   2. Select correct Python interpreter (Ctrl+Shift+P > Python: Select Interpreter)")
    print("   3. The bot will work even with VS Code warnings")

if __name__ == "__main__":
    main()
