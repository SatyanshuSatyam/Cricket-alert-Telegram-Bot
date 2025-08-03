# 🏏 Cricket Telegram Bot

A Python Telegram bot that delivers live cricket match updates using Cricketdata APIs. Get real-time scores, milestone notifications, and match results for cricket matches.

## ✨ Features

- **🔴 Live Updates**: Real-time scores every 15 minutes during live matches
- **🎯 Smart Filtering**: Shows only current month + next month matches
- **🌍 Priority System**: International matches shown first with priority indicators
- **📊 Notifications**: Milestone alerts (centuries, fifties, wickets) and match results
- **🚫 No Spam**: Smart duplicate detection prevents notification spam
- **📱 Easy Commands**: Simple bot commands for subscription management

## 🚀 Installation & Setup

### Prerequisites
- **Python 3.8 or higher**
- **Telegram Bot Token** from [@BotFather](https://t.me/BotFather)
- **Internet connection**

### Step 1: Get Your Bot Token
1. Open Telegram and message [@BotFather](https://t.me/BotFather)
2. Send `/newbot` and follow the instructions
3. Choose a name and username for your bot
4. Copy the bot token (looks like: `1234567890:ABCdefGHIjklMNOpqrsTUVwxyz`)

### Step 2: Download and Setup
1. **Download the project files** to a folder on your computer
2. **Open Command Prompt/Terminal** in the project folder

### Step 3: Install Dependencies
\`\`\`bash
# Install required packages
pip install python-telegram-bot==20.7 aiohttp==3.9.1 python-dotenv==1.0.0
\`\`\`

**If you get permission errors, try:**
\`\`\`bash
pip install --user python-telegram-bot==20.7 aiohttp==3.9.1 python-dotenv==1.0.0
\`\`\`

### Step 4: Configure Bot Token
1. **Copy the example environment file:**
   - Copy `.env.example` and rename it to `.env`
   
2. **Edit the `.env` file:**
   - Open `.env` in any text editor (Notepad, VS Code, etc.)
   - Replace `your_telegram_bot_token_here` with your actual bot token
   
   \`\`\`env
   TELEGRAM_BOT_TOKEN=1234567890:ABCdefGHIjklMNOpqrsTUVwxyz
   CRICKET_API_KEY=48705b56-d731-44f3-8e2a-ec0fbc1a5290
   LOG_LEVEL=INFO
   DATABASE_PATH=data/cricket_bot.db
   UPDATE_INTERVAL=900
   CLEANUP_INTERVAL=3600
   MAX_NOTIFICATIONS_PER_USER=10
   DUPLICATE_THRESHOLD_MINUTES=30
   \`\`\`

### Step 5: Run the Bot
\`\`\`bash
python run_bot.py
\`\`\`

You should see:
\`\`\`
🏏 Cricket Telegram Bot
==================================================
✅ Python 3.x detected
📁 Created data directory
✅ Configuration validated
🚀 Starting bot... Press Ctrl+C to stop
==================================================
\`\`\`

## 🎯 How to Use

### Bot Commands
- `/start` - Welcome message and setup
- `/matches` - View current month's cricket matches (international matches shown first)
- `/live` - Current live scores for your subscribed matches
- `/subscribe` - Subscribe to match notifications
- `/unsubscribe` - Stop all notifications
- `/status` - Check your subscription status
- `/help` - Show help message

### Getting Started
1. **Find your bot on Telegram** (search for the username you gave it)
2. **Send `/start`** to initialize the bot
3. **Send `/matches`** to see available matches
4. **Click "Subscribe"** buttons for matches you want to follow
5. **Send `/live`** to see live scores for your subscribed matches

## 📊 Features Explained

### Smart Match Filtering
- Shows only **current month + next month** matches
- No overwhelming year-long lists
- Automatically filters out old matches

### International Match Priority
- 🌍 **International matches** shown first with 🔥 indicators
- 🏠 **Domestic matches** shown in separate section
- Priority subscription buttons for international games

### Live Updates
- Updates every **15 minutes** during live matches
- **Milestone notifications** for centuries, fifties, wickets
- **Match result alerts** when games finish
- **No duplicate notifications** - smart filtering prevents spam

## 🔧 Configuration

### Environment Variables (.env file)
| Variable | Description | Default |
|----------|-------------|---------|
| `TELEGRAM_BOT_TOKEN` | Your Telegram bot token | Required |
| `CRICKET_API_KEY` | Cricket API key | Provided |
| `LOG_LEVEL` | Logging level (INFO/DEBUG/WARNING/ERROR) | INFO |
| `UPDATE_INTERVAL` | Update frequency in seconds | 900 (15 min) |
| `DATABASE_PATH` | SQLite database location | data/cricket_bot.db |

### Customizing Update Frequency
Edit `.env` file:
\`\`\`env
# Update every 10 minutes (600 seconds)
UPDATE_INTERVAL=600

# Update every 30 minutes (1800 seconds)  
UPDATE_INTERVAL=1800
\`\`\`

## 📁 Project Structure
\`\`\`
cricket-telegram-bot/
├── main.py                 # Main bot logic and commands
├── run_bot.py             # Bot runner with error handling
├── cricket_api.py         # Cricket API integration
├── match_parser.py        # Match data parsing and filtering
├── notification_manager.py # Notification system
├── database.py            # Database operations
├── config.py              # Configuration settings
├── bot_manager.py         # Single instance management
├── requirements.txt       # Python dependencies
├── .env.example          # Environment template
├── .env                  # Your configuration (create this)
└── README.md             # This file
\`\`\`

## 🚨 Troubleshooting

### Common Issues

#### 1. "Import could not be resolved" errors in VS Code
- **Solution**: Install packages first, then restart VS Code
- The bot will still work even if VS Code shows import warnings

#### 2. "Conflict: terminated by other getUpdates request"
- **Cause**: Multiple bot instances running
- **Solution**: 
  \`\`\`bash
  # Wait 2-3 minutes, then try again
  python run_bot.py
  \`\`\`
  - Or close all Python processes and restart

#### 3. Bot not responding on Telegram
- Check if `TELEGRAM_BOT_TOKEN` is correct in `.env` file
- Make sure you sent `/start` to the bot first
- Check the console for error messages

#### 4. "Permission denied" when installing packages
- **Windows**: Run Command Prompt as Administrator
- **Mac/Linux**: Use `pip install --user` instead
- Or try: `python -m pip install --user package-name`

#### 5. No matches showing
- Check internet connection
- Verify Cricket API is working
- Try refreshing with `/matches` command

### Debug Mode
For detailed logging, edit `.env`:
\`\`\`env
LOG_LEVEL=DEBUG
\`\`\`

Then restart the bot to see detailed logs.

### Getting Help
1. Check the console output for error messages
2. Look in `logs/cricket_bot.log` for detailed logs
3. Make sure all prerequisites are installed
4. Verify your bot token is correct

## 🎉 Success Indicators

When everything is working correctly:
- ✅ Bot responds to `/start` command
- ✅ `/matches` shows current month's matches with international priority
- ✅ You can subscribe to matches
- ✅ `/live` shows live scores for subscribed matches
- ✅ No error messages in console

## 📝 Notes

- **API Limits**: The bot is optimized for 100 API calls per day
- **Database**: Uses SQLite for local storage (no external database needed)
- **Updates**: Live scores update every 15 minutes automatically
- **Storage**: All data stored locally in `data/` folder
- **Logs**: Application logs saved in `logs/` folder

## 🛑 Stopping the Bot

To stop the bot:
1. Press `Ctrl+C` in the terminal where it's running
2. Wait for graceful shutdown message
3. The bot will clean up and stop properly

---

**Made with ❤️ for cricket fans! 🏏**

*For deployment options (Docker, AWS, etc.), please ask separately.*
\`\`\`

```python file="stop_bot.py"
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
