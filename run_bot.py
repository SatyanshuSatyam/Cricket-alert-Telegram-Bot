#!/usr/bin/env python3
"""
Cricket Telegram Bot Runner
"""

import asyncio
import logging
import signal
import sys
import os
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from bot_manager import BotManager

def setup_logging():
    """Setup logging configuration"""
    from config import LOG_LEVEL, LOG_FORMAT
    
    # Create logs directory if it doesn't exist
    logs_dir = Path("logs")
    logs_dir.mkdir(exist_ok=True)
    
    # Configure logging
    logging.basicConfig(
        level=getattr(logging, LOG_LEVEL),
        format=LOG_FORMAT,
        handlers=[
            logging.FileHandler('logs/cricket_bot.log'),
            logging.StreamHandler(sys.stdout)
        ]
    )

def validate_environment():
    """Validate environment setup"""
    from config import TELEGRAM_BOT_TOKEN, CRICKET_API_KEY
    
    if not TELEGRAM_BOT_TOKEN or TELEGRAM_BOT_TOKEN == "YOUR_TELEGRAM_BOT_TOKEN":
        print("❌ TELEGRAM_BOT_TOKEN not configured!")
        print("   Please edit .env file with your bot token from @BotFather")
        print("   Get your token: https://t.me/BotFather")
        return False
    
    if not CRICKET_API_KEY:
        print("❌ CRICKET_API_KEY not configured!")
        return False
    
    # Check if data directory exists
    data_dir = Path("data")
    if not data_dir.exists():
        data_dir.mkdir(exist_ok=True)
        print("📁 Created data directory")
    
    return True

def check_for_conflicts():
    """Check for bot conflicts and handle them"""
    bot_manager = BotManager()
    
    if bot_manager.is_bot_running():
        print("⚠️  Another instance of the bot is already running!")
        print("\nOptions:")
        print("1. Stop the existing bot and start new one")
        print("2. Exit and let the existing bot continue")
        
        while True:
            choice = input("\nEnter your choice (1 or 2): ").strip()
            
            if choice == "1":
                if bot_manager.stop_existing_bot():
                    print("✅ Existing bot stopped. Starting new instance...")
                    break
                else:
                    print("❌ Failed to stop existing bot. Exiting...")
                    return False
            elif choice == "2":
                print("👋 Exiting. Existing bot will continue running.")
                return False
            else:
                print("Invalid choice. Please enter 1 or 2.")
    
    return True

async def main():
    """Main function to run the bot"""
    print("🏏 Cricket Telegram Bot")
    print("=" * 50)
    
    # Setup logging
    setup_logging()
    logger = logging.getLogger(__name__)
    
    # Validate environment
    if not validate_environment():
        sys.exit(1)
    
    # Check for conflicts
    if not check_for_conflicts():
        sys.exit(0)
    
    # Create bot manager
    bot_manager = BotManager()
    
    # Import and start bot
    try:
        from main import CricketBot
        
        logger.info("Starting Cricket Telegram Bot...")
        print("🚀 Starting bot... Press Ctrl+C to stop")
        print("=" * 50)
        
        # Create PID file
        bot_manager.create_pid_file()
        
        bot = CricketBot()
        
        # Setup signal handlers for graceful shutdown
        shutdown_event = asyncio.Event()

        def signal_handler(signum, frame):
            logger.info(f"Received signal {signum}, initiating shutdown...")
            bot_manager.remove_pid_file()
            shutdown_event.set()

        signal.signal(signal.SIGINT, signal_handler)
        signal.signal(signal.SIGTERM, signal_handler)

        # Create a task to monitor shutdown
        async def shutdown_monitor():
            await shutdown_event.wait()
            bot.is_running = False

        # Start both the bot and shutdown monitor
        await asyncio.gather(
            bot.start_bot(),
            shutdown_monitor(),
            return_exceptions=True
        )
        
    except KeyboardInterrupt:
        logger.info("Bot stopped by user")
        print("\n👋 Bot stopped by user")
    except Exception as e:
        logger.error(f"Fatal error: {str(e)}")
        print(f"\n❌ Fatal error: {str(e)}")
        
        # Check if it's a conflict error
        if "Conflict" in str(e) and "getUpdates" in str(e):
            print("\n🔍 This error suggests another bot instance is running.")
            print("💡 Solutions:")
            print("   1. Wait 2-3 minutes and try again")
            print("   2. Check Task Manager for other Python processes")
            print("   3. Restart your computer if the issue persists")
        
        sys.exit(1)
    finally:
        # Clean up
        bot_manager.remove_pid_file()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n👋 Goodbye!")
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")
        sys.exit(1)
