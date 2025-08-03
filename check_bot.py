#!/usr/bin/env python3
"""
Check Bot Status Script
"""

import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from bot_manager import BotManager

def main():
    """Check bot status"""
    print("🔍 Cricket Bot Status Checker")
    print("=" * 35)
    
    bot_manager = BotManager()
    
    if bot_manager.is_bot_running():
        try:
            with open(bot_manager.pid_file, 'r') as f:
                pid = f.read().strip()
            print(f"✅ Bot is RUNNING (PID: {pid})")
        except Exception:
            print("⚠️  Bot appears to be running but can't read PID")
    else:
        print("❌ Bot is NOT running")
        
        # Clean up stale files
        if bot_manager.pid_file.exists():
            print("🧹 Cleaning up stale files...")
            bot_manager.remove_pid_file()
            print("✅ Cleanup completed")

if __name__ == "__main__":
    main()
