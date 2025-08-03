import asyncio
import logging
from datetime import datetime
from typing import Dict
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application, CommandHandler, CallbackQueryHandler, 
    ContextTypes, MessageHandler, filters
)

from cricket_api import CricketAPI
from database import Database
from match_parser import MatchParser
from notification_manager import NotificationManager
from config import (
    TELEGRAM_BOT_TOKEN, UPDATE_INTERVAL, CLEANUP_INTERVAL,
    LOG_LEVEL, LOG_FORMAT, MATCH_DISPLAY_CONFIG
)

# Configure logging
logging.basicConfig(level=getattr(logging, LOG_LEVEL), format=LOG_FORMAT)
logger = logging.getLogger(__name__)

# Define format emojis
FORMAT_EMOJIS = {
    'test': '🏏',
    'odi': '🌍',
    't20': '🔥',
    't10': '⚡️',
    'league': '🏆',
    'domestic': '🏠'
}

class CricketBot:
    def __init__(self):
        self.application = Application.builder().token(TELEGRAM_BOT_TOKEN).build()
        self.db = Database()
        self.parser = MatchParser()
        self.cricket_api = CricketAPI()
        self.notification_manager = NotificationManager(self.application.bot, self.db)
        self.is_running = False
        
    async def start_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /start command"""
        user = update.effective_user
        self.db.add_user(user.id, user.username, user.first_name, user.last_name)
    
        welcome_message = f"""
🏏 **Welcome to Cricket Live Bot!** 🏏

Hello {user.first_name}! I'll keep you updated with live cricket scores and match notifications.

**Available Commands:**
🔸 /matches - View current cricket matches
🔸 /live - Current live match scores  
🔸 /subscribe - Subscribe to match notifications
🔸 /unsubscribe - Stop notifications
🔸 /status - Check your subscription status
🔸 /help - Show this help message

**Features:**
✅ Live score updates every 15 minutes
✅ Milestone notifications (50s, 100s, wickets)
✅ Match result alerts
✅ Current matches only (live and upcoming)
✅ No spam - smart duplicate detection

Ready to get started? Use /matches to see current games!
    """
    
        await update.message.reply_text(welcome_message, parse_mode='Markdown')
    
    async def help_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /help command"""
        help_text = """
🏏 **Cricket Bot Help** 🏏

**Commands:**
• `/start` - Welcome message and setup
• `/matches` - List current cricket matches
• `/live` - Current live match scores
• `/subscribe` - Subscribe to match notifications
• `/unsubscribe` - Stop all notifications
• `/status` - Check subscription status

**Features:**
🔴 **Live Updates**: Get real-time scores every 15 minutes
🎯 **Milestones**: Alerts for centuries, fifties, and wickets
🏆 **Results**: Match completion notifications
🌍 **Current Matches**: Shows live and upcoming matches only
🚫 **No Spam**: Smart duplicate detection

**How to Subscribe:**
1. Use `/matches` to see current matches
2. Click on a match to subscribe
3. Get live updates automatically!

**Need Help?**
Contact support or check our FAQ for common issues.
    """
    
        await update.message.reply_text(help_text, parse_mode='Markdown')
    
    async def matches_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /matches command - Show simplified current matches"""
        try:
            await update.message.reply_text("🔍 Fetching current cricket matches...")
    
            # Get current matches only
            async with CricketAPI() as api:
                matches = await api.get_matches_list()

            if not matches:
                await update.message.reply_text(
                    "😔 No current cricket matches found at the moment.\n"
                    "Please try again later."
                )
                return

            # Limit matches for better UX
            max_matches = MATCH_DISPLAY_CONFIG['max_matches_per_page']
            matches = matches[:max_matches]

            # Separate international and domestic matches
            international_matches = []
            domestic_matches = []
        
            for match in matches:
                if self.parser.is_international_match(match):
                    international_matches.append(match)
                else:
                    domestic_matches.append(match)

            message = f"🏏 **CURRENT CRICKET MATCHES** 🏏\n"
            message += f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n\n"

            keyboard = []
            match_counter = 0
        
            # Show international matches first
            if international_matches:
                message += f"🌍 **INTERNATIONAL MATCHES**\n\n"
            
                for match in international_matches:
                    match_counter += 1
                    match_display = self._format_simple_match(match)
                
                    if not match_display:
                        continue
                
                    message += f"**{match_counter}.** {match_display}\n"
                
                    # Create side-by-side buttons for each match
                    match_id = match.get('id', '')
                    if match_id:
                        # Check if match is completed
                        status = match.get('status', '').lower()
                        if any(word in status for word in ['won', 'result', 'completed']):
                            keyboard.append([
                                InlineKeyboardButton(f"📊 Match {match_counter} Details", callback_data=f"details_{match_id}"),
                                InlineKeyboardButton(f"🏆 Result", callback_data=f"result_{match_id}")
                            ])
                        else:
                            keyboard.append([
                                InlineKeyboardButton(f"🔔 Subscribe Match {match_counter}", callback_data=f"subscribe_{match_id}"),
                                InlineKeyboardButton(f"📊 Details", callback_data=f"details_{match_id}")
                            ])
                
                    message += f"\n"
        
            # Show domestic matches
            if domestic_matches:
                message += f"🏠 **DOMESTIC & OTHER MATCHES**\n\n"
            
                for match in domestic_matches:
                    match_counter += 1
                    match_display = self._format_simple_match(match)
                
                    if not match_display:
                        continue
                
                    message += f"**{match_counter}.** {match_display}\n"
                
                    # Create side-by-side buttons for each match
                    match_id = match.get('id', '')
                    if match_id:
                        # Check if match is completed
                        status = match.get('status', '').lower()
                        if any(word in status for word in ['won', 'result', 'completed']):
                            keyboard.append([
                                InlineKeyboardButton(f"📊 Match {match_counter} Details", callback_data=f"details_{match_id}"),
                                InlineKeyboardButton(f"🏆 Result", callback_data=f"result_{match_id}")
                            ])
                        else:
                            keyboard.append([
                                InlineKeyboardButton(f"🔔 Subscribe Match {match_counter}", callback_data=f"subscribe_{match_id}"),
                                InlineKeyboardButton(f"📊 Details", callback_data=f"details_{match_id}")
                            ])
                
                    message += f"\n"

            # Add summary
            message += f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
            message += f"📊 Total: {len(international_matches + domestic_matches)} matches\n"
            message += f"🔄 Use /live for subscribed live scores"

            # Add navigation buttons
            keyboard.append([
                InlineKeyboardButton("🔄 Refresh", callback_data="refresh_matches"),
                InlineKeyboardButton("📋 My Subscriptions", callback_data="my_subscriptions")
            ])

            reply_markup = InlineKeyboardMarkup(keyboard)
            await update.message.reply_text(message, parse_mode='Markdown', reply_markup=reply_markup)

        except Exception as e:
            logger.error(f"Error in matches command: {str(e)}")
            await update.message.reply_text(
                "❌ Sorry, I couldn't fetch the matches right now. Please try again later."
            )

    def _get_match_short_name(self, match: Dict) -> str:
        """Get short name for match"""
        teams = match.get('teamInfo', [])
        if len(teams) >= 2:
            team1 = teams[0].get('shortname', teams[0].get('name', 'T1'))
            team2 = teams[1].get('shortname', teams[1].get('name', 'T2'))
            return f"{team1} vs {team2}"
        return "Match"
    
    async def live_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /live command - Show only subscribed live matches"""
        try:
            user_id = update.effective_user.id
            
            # Get user's subscriptions first
            subscriptions = self.db.get_user_subscriptions(user_id)
            
            if not subscriptions:
                await update.message.reply_text(
                    "📭 **No Active Subscriptions**\n\n"
                    "You haven't subscribed to any matches yet!\n\n"
                    "🔸 Use /matches to see current matches\n"
                    "🔸 Click subscribe button for matches you want to follow\n"
                    "🔸 Then use /live to see your live scores"
                )
                return
            
            await update.message.reply_text("🔴 Fetching live scores for your subscribed matches...")
            
            # Get only subscribed match IDs
            subscribed_match_ids = [sub['match_id'] for sub in subscriptions]
            
            # Fetch live scores only for subscribed matches
            async with CricketAPI() as api:
                live_matches = await api.get_current_matches(subscribed_match_ids)
            
            if not live_matches:
                # Check if any subscribed matches are currently live
                message = "😴 **No Live Matches Right Now**\n\n"
                message += f"You're subscribed to {len(subscriptions)} match(es):\n"
                
                for i, sub in enumerate(subscriptions, 1):
                    message += f"{i}. {sub['match_name']}\n"
                
                message += f"\n💡 Live scores will appear here when your matches start!"
                message += f"\n🔄 Use /matches to subscribe to more matches"
                
                await update.message.reply_text(message, parse_mode='Markdown')
                return
            
            # Display live matches with professional formatting
            message = f"🔴 **YOUR LIVE CRICKET MATCHES** 🔴\n"
            message += f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n\n"
            
            for i, match in enumerate(live_matches, 1):
                parsed_match = self.parser.parse_live_match(match)
                
                if parsed_match:
                    match_display = self.parser.format_live_match_professional(parsed_match)
                    message += f"{match_display}\n\n"
                    
                    if i < len(live_matches):
                        message += f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n\n"
            
            # Add footer
            message += f"🔄 Updates every {UPDATE_INTERVAL//60} minutes\n"
            message += f"📊 Use /status to manage subscriptions"
            
            await update.message.reply_text(message, parse_mode='Markdown')
            
        except Exception as e:
            logger.error(f"Error in live command: {str(e)}")
            await update.message.reply_text(
                "❌ Sorry, I couldn't fetch live scores right now. Please try again later."
            )
    
    async def subscribe_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /subscribe command"""
        await update.message.reply_text(
            "🔔 **Subscribe to Match Notifications**\n\n"
            "Use /matches to see current matches and click the subscribe button for any match you want to follow!\n\n"
            "You'll receive:\n"
            "• Live score updates every 15 minutes\n"
            "• Milestone alerts (50s, 100s, wickets)\n"
            "• Match result notifications\n"
            "• No duplicate notifications"
        )
    
    async def unsubscribe_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /unsubscribe command"""
        user_id = update.effective_user.id
        
        subscriptions = self.db.get_user_subscriptions(user_id)
        
        if not subscriptions:
            await update.message.reply_text(
                "📭 You don't have any active subscriptions.\n"
                "Use /matches to subscribe to current matches!"
            )
            return
        
        # Unsubscribe from all matches
        unsubscribed_count = self.db.unsubscribe_from_match(user_id)
        
        await update.message.reply_text(
            f"✅ Successfully unsubscribed from {unsubscribed_count} match(es).\n"
            "You won't receive any more notifications.\n\n"
            "Use /matches anytime to subscribe again!"
        )
    
    async def status_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /status command"""
        user_id = update.effective_user.id
        subscriptions = self.db.get_user_subscriptions(user_id)
        
        if not subscriptions:
            await update.message.reply_text(
                "📭 **Subscription Status: No Active Subscriptions**\n\n"
                "You're not subscribed to any matches.\n"
                "Use /matches to find and subscribe to current games!"
            )
            return
        
        message = f"📊 **Your Subscription Status**\n\n"
        message += f"🔔 Active Subscriptions: {len(subscriptions)}\n\n"
        
        for i, sub in enumerate(subscriptions, 1):
            message += f"{i}. {sub['match_name']}\n"
            message += f"   📅 Subscribed: {sub['created_at'][:10]}\n\n"
        
        message += "Use /unsubscribe to stop all notifications."
        
        await update.message.reply_text(message, parse_mode='Markdown')
    
    async def handle_callback(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle inline keyboard callbacks"""
        query = update.callback_query
        await query.answer()
        
        if query.data.startswith("subscribe_"):
            match_id = query.data.replace("subscribe_", "")
            user_id = query.from_user.id
        
            try:
                # Get match details from current matches API
                async with CricketAPI() as api:
                    matches = await api.get_matches_list()
            
                match_data = None
                for match in matches:
                    if match.get('id') == match_id:
                        match_data = match
                        break
            
                if not match_data:
                    await query.edit_message_text(
                        "❌ Sorry, this match is no longer available for subscription."
                    )
                    return
            
                # Create professional match name
                teams = match_data.get('teamInfo', [])
                if len(teams) >= 2:
                    team1 = teams[0].get('name', 'Team 1')
                    team2 = teams[1].get('name', 'Team 2')
                    match_name = f"{team1} vs {team2}"
                else:
                    match_name = match_data.get('name', 'Unknown Match')
            
                # Add format and date to match name
                match_format = self.parser._extract_format(match_data.get('matchType', ''))
                date_str = match_data.get('date', '')
                if date_str:
                    formatted_date = self.parser._format_date(date_str)
                    match_name += f" ({match_format} - {formatted_date})"
            
                # Subscribe user
                if self.db.subscribe_to_match(user_id, match_id, match_name):
                    success_message = f"✅ **SUBSCRIBED SUCCESSFULLY!**\n\n"
                    success_message += f"🏏 **Match:** {match_name}\n\n"
                    success_message += f"**You'll receive:**\n"
                    success_message += f"🔴 Live score updates\n"
                    success_message += f"🎯 Milestone notifications\n"
                    success_message += f"🏆 Match result alerts\n\n"
                    success_message += f"📊 Use /live to see live scores"
                
                    await query.edit_message_text(success_message, parse_mode='Markdown')
                else:
                    await query.edit_message_text(
                        f"ℹ️ **Already subscribed to this match!**\n\n"
                        f"📊 Use /live to see live scores\n"
                        f"📋 Use /status to manage subscriptions"
                    )
                
            except Exception as e:
                logger.error(f"Error in subscription callback: {str(e)}")
                await query.edit_message_text(
                    "❌ Sorry, there was an error. Please try again later."
                )
    
        elif query.data.startswith("details_"):
            match_id = query.data.replace("details_", "")
        
            try:
                # Get match details
                async with CricketAPI() as api:
                    matches = await api.get_matches_list()
            
                match_data = None
                for match in matches:
                    if match.get('id') == match_id:
                        match_data = match
                        break
            
                if not match_data:
                    await query.edit_message_text("❌ Match details not available.")
                    return
            
                # Parse and format detailed match info
                parsed_match = self.parser.parse_live_match(match_data)
                if parsed_match:
                    details = self.parser.format_match_summary(parsed_match)
                    await query.edit_message_text(details, parse_mode='Markdown')
                else:
                    await query.edit_message_text("❌ Could not load match details.")
                
            except Exception as e:
                logger.error(f"Error getting match details: {str(e)}")
                await query.edit_message_text("❌ Error loading match details.")
    
        elif query.data.startswith("result_"):
            match_id = query.data.replace("result_", "")
        
            try:
                # Get match result details
                async with CricketAPI() as api:
                    matches = await api.get_matches_list()
            
                match_data = None
                for match in matches:
                    if match.get('id') == match_id:
                        match_data = match
                        break
            
                if not match_data:
                    await query.edit_message_text("❌ Match result not available.")
                    return
            
                # Format match result
                result_message = self._format_match_result(match_data)
                await query.edit_message_text(result_message, parse_mode='Markdown')
                
            except Exception as e:
                logger.error(f"Error getting match result: {str(e)}")
                await query.edit_message_text("❌ Error loading match result.")
    
        elif query.data == "refresh_matches":
            await query.edit_message_text("🔄 Refreshing matches...")
            await self.matches_command(update, context)
        
        elif query.data == "my_subscriptions":
            await self.status_command(update, context)
    
    def _format_simple_match(self, match: Dict) -> str:
        """Format match in simple format - teams and date/time only"""
        try:
            teams = match.get('teamInfo', [])
            if len(teams) < 2:
                return ""
            
            team1 = teams[0].get('name', 'TBD')
            team2 = teams[1].get('name', 'TBD')
            
            # Get match format emoji
            match_format = self.parser._extract_format(match.get('matchType', ''))
            format_emoji = FORMAT_EMOJIS.get(match_format.lower(), '🏏')
            
            # Simple display: Teams and Date/Time only
            display = f"{format_emoji} **{team1} vs {team2}**\n"
            
            # Add date/time
            date_str = match.get('date', '')
            if date_str:
                formatted_date = self.parser._format_date(date_str)
                display += f"   📅 {formatted_date}"
            else:
                display += f"   📅 Time TBD"
            
            # Add status if live or completed
            status = match.get('status', '').lower()
            if 'live' in status:
                display += f" 🔴 LIVE"
            elif any(word in status for word in ['won', 'result', 'completed']):
                display += f" ✅ Completed"
            
            return display
            
        except Exception as e:
            logger.error(f"Error formatting simple match: {str(e)}")
            return ""

    def _format_match_result(self, match_data: Dict) -> str:
        """Format completed match result"""
        try:
            teams = match_data.get('teamInfo', [])
            if len(teams) < 2:
                return "❌ Match result not available"
            
            team1 = teams[0].get('name', 'Team 1')
            team2 = teams[1].get('name', 'Team 2')
            
            result = f"🏆 **MATCH RESULT**\n\n"
            result += f"🏏 **{team1} vs {team2}**\n"
            result += f"📍 {match_data.get('venue', 'Unknown Venue')}\n\n"
            
            # Add scores if available
            scores = match_data.get('score', [])
            if scores:
                result += f"📊 **SCORECARD:**\n"
                for score in scores:
                    inning = score.get('inning', 'Team')
                    runs = score.get('r', 0)
                    wickets = score.get('w', 0)
                    overs = score.get('o', 0)
                    result += f"• {inning}: {runs}/{wickets} ({overs} ov)\n"
                result += f"\n"
            
            # Add match status/result
            status = match_data.get('status', 'Match Completed')
            result += f"🎉 **{status}**"
            
            return result
            
        except Exception as e:
            logger.error(f"Error formatting match result: {str(e)}")
            return "❌ Error displaying match result"

    async def update_loop(self):
        """Main update loop for fetching and sending notifications"""
        logger.info("Starting update loop...")
        
        while self.is_running:
            try:
                # Get subscribed match IDs first
                subscribed_match_ids = self.db.get_all_subscribed_match_ids()
                
                if subscribed_match_ids:
                    async with CricketAPI() as api:
                        live_matches = await api.get_current_matches(subscribed_match_ids)
                    
                    if live_matches:
                        await self.notification_manager.process_match_updates(live_matches)
                        logger.info(f"Processed {len(live_matches)} live matches")
                else:
                    logger.info("No subscribed matches, skipping update")
                
                await asyncio.sleep(UPDATE_INTERVAL)
                
            except Exception as e:
                logger.error(f"Error in update loop: {str(e)}")
                await asyncio.sleep(60)  # Wait 1 minute before retrying
    
    async def cleanup_loop(self):
        """Cleanup loop for database maintenance"""
        while self.is_running:
            try:
                self.notification_manager.cleanup_old_notifications()
                await asyncio.sleep(CLEANUP_INTERVAL)
            except Exception as e:
                logger.error(f"Error in cleanup loop: {str(e)}")
                await asyncio.sleep(3600)  # Wait 1 hour before retrying
    
    def setup_handlers(self):
        """Setup command and callback handlers"""
        self.application.add_handler(CommandHandler("start", self.start_command))
        self.application.add_handler(CommandHandler("help", self.help_command))
        self.application.add_handler(CommandHandler("matches", self.matches_command))
        self.application.add_handler(CommandHandler("live", self.live_command))
        self.application.add_handler(CommandHandler("subscribe", self.subscribe_command))
        self.application.add_handler(CommandHandler("unsubscribe", self.unsubscribe_command))
        self.application.add_handler(CommandHandler("status", self.status_command))
        self.application.add_handler(CallbackQueryHandler(self.handle_callback))
    
    async def start_bot(self):
        """Start the bot and background tasks"""
        self.setup_handlers()
        self.is_running = True
    
        try:
            # Start the bot
            await self.application.initialize()
            await self.application.start()
            await self.application.updater.start_polling()
        
            logger.info("Cricket Bot started successfully!")
        
            # Start background tasks
            update_task = asyncio.create_task(self.update_loop())
            cleanup_task = asyncio.create_task(self.cleanup_loop())
        
            # Keep the bot running
            await asyncio.gather(update_task, cleanup_task, return_exceptions=True)
        
        except KeyboardInterrupt:
            logger.info("Received keyboard interrupt")
        except Exception as e:
            logger.error(f"Error in start_bot: {e}")
        finally:
            await self.stop_bot()
    
    async def stop_bot(self):
        """Stop the bot gracefully"""
        try:
            logger.info("Stopping bot gracefully...")
            self.is_running = False
        
            # Stop the updater first
            if hasattr(self.application, 'updater') and self.application.updater.running:
                await self.application.updater.stop()
        
            # Stop the application if it's running
            if hasattr(self.application, 'running') and self.application.running:
                await self.application.stop()
        
            # Close cricket API
            if hasattr(self.cricket_api, 'close'):
                await self.cricket_api.close()
            
            logger.info("Bot stopped successfully")
        
        except Exception as e:
            logger.error(f"Error during shutdown: {e}")

if __name__ == "__main__":
    bot = CricketBot()
    asyncio.run(bot.start_bot())
