import os
from typing import Dict
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# API Configuration
CRICKET_API_KEY = os.getenv("CRICKET_API_KEY", "48705b56-d731-44f3-8e2a-ec0fbc1a5290")
CRICKET_API_BASE_URL = "https://api.cricapi.com/v1"

# Telegram Bot Configuration
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "YOUR_TELEGRAM_BOT_TOKEN")

# Update intervals (in seconds)
UPDATE_INTERVAL = int(os.getenv("UPDATE_INTERVAL", "900"))  # 15 minutes
CLEANUP_INTERVAL = int(os.getenv("CLEANUP_INTERVAL", "3600"))  # 1 hour

# API Rate Limiting
MAX_API_CALLS_PER_DAY = 100
API_CALL_INTERVAL = 864  # 86400 seconds / 100 calls

# Database Configuration
DATABASE_PATH = os.getenv("DATABASE_PATH", "data/cricket_bot.db")

# Logging Configuration
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"

# International Teams for priority matching
INTERNATIONAL_TEAMS = {
    "India", "Australia", "England", "South Africa", "New Zealand", 
    "Pakistan", "Sri Lanka", "West Indies", "Bangladesh", "Afghanistan",
    "Ireland", "Zimbabwe", "Netherlands", "Scotland", "UAE", "Nepal",
    "Oman", "Papua New Guinea", "Namibia", "USA"
}

# Match Format Emojis
FORMAT_EMOJIS: Dict[str, str] = {
    "Test": "🏏",
    "ODI": "🥎", 
    "T20I": "⚡",
    "T20": "⚡",
    "One Day": "🥎",
    "First Class": "🏏"
}

# Notification Settings
MAX_NOTIFICATIONS_PER_USER = int(os.getenv("MAX_NOTIFICATIONS_PER_USER", "10"))
DUPLICATE_THRESHOLD_MINUTES = int(os.getenv("DUPLICATE_THRESHOLD_MINUTES", "30"))

# Display Configuration
MATCH_DISPLAY_CONFIG = {
    'show_toss': True,
    'show_venue': True,
    'show_series': True,
    'max_matches_per_page': 15,
    'use_professional_format': True,
    'filter_by_current_month': True,
    'prioritize_international': True
}

# Professional Display Emojis
DISPLAY_EMOJIS = {
    'live': '🔴',
    'upcoming': '📅',
    'completed': '✅',
    'venue': '🏟️',
    'toss': '🪙',
    'series': '🏆',
    'score': '📊',
    'wicket': '🎯',
    'boundary': '⚡',
    'milestone': '🎉'
}
