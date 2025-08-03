#!/usr/bin/env python3
"""
Stop Cricket Bot Script
"""

import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from bot_manager import BotManager

def main():
    """Stop all bot instances"""
    print("🛑 Cricket Bot Stopper")
    print("=" * 30)
    
    bot_manager = BotManager()
    
    if not bot_manager.is_bot_running():
        print("✅ No bot instances are currently running.")
        return
    
    print("🔍 Found running bot instance. Stopping...")
    
    if bot_manager.stop_existing_bot():
        print("✅ Bot stopped successfully!")
    else:
        print("❌ Failed to stop bot. Try closing all Python terminals.")

if __name__ == "__main__":
    main()
