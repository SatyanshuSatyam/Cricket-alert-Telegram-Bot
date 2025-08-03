import asyncio
import logging
from typing import Dict, List, Set
from datetime import datetime, timedelta
from telegram import Bot
from telegram.error import TelegramError

from database import Database
from match_parser import MatchParser
from config import DUPLICATE_THRESHOLD_MINUTES

logger = logging.getLogger(__name__)

class NotificationManager:
    def __init__(self, bot: Bot, database: Database):
        self.bot = bot
        self.db = database
        self.parser = MatchParser()
        self.sent_notifications: Set[str] = set()
        
    async def process_match_updates(self, matches: List[Dict]):
        """Process match updates only for subscribed matches"""
        if not matches:
            logger.info("No subscribed live matches to process")
            return
            
        for match in matches:
            if not match or not match.get('id'):
                continue
                
            match_id = match['id']
            subscribers = self.db.get_match_subscribers(match_id)
            
            if not subscribers:
                logger.info(f"No subscribers for match {match_id}, skipping")
                continue
                
            logger.info(f"Processing match {match_id} for {len(subscribers)} subscribers")
            
            # Parse match data
            parsed_match = self.parser.parse_live_match(match)
            
            # Generate notifications
            notifications = self._generate_notifications(parsed_match)
            
            # Send notifications to subscribers
            for notification in notifications:
                await self._send_to_subscribers(subscribers, match_id, notification)
    
    def _generate_notifications(self, match: Dict) -> List[Dict]:
        """Generate notifications based on match events"""
        notifications = []
        
        if not match or not match.get('is_live'):
            return notifications
        
        # Score update notification
        if match.get('scores'):
            notification = {
                'type': 'score_update',
                'title': f"🏏 {match.get('name', 'Match')} - Score Update",
                'content': self._format_score_update(match),
                'priority': 'normal'
            }
            notifications.append(notification)
        
        # Milestone notifications
        milestones = match.get('milestones', [])
        for milestone in milestones:
            notification = {
                'type': 'milestone',
                'title': f"🎯 Milestone Alert!",
                'content': f"🏏 {match.get('name', 'Match')}\n🎉 {milestone.get('description', '')}",
                'priority': 'high'
            }
            notifications.append(notification)
        
        # Match status changes
        status = match.get('status', '').lower()
        if 'won' in status or 'result' in status:
            notification = {
                'type': 'match_result',
                'title': f"🏆 Match Result",
                'content': self._format_match_result(match),
                'priority': 'high'
            }
            notifications.append(notification)
        
        return notifications
    
    def _format_score_update(self, match: Dict) -> str:
        """Format score update with professional display"""
        return self.parser.format_live_match_professional(match)
    
    def _format_match_result(self, match: Dict) -> str:
        """Format match result message"""
        content = f"🏆 **MATCH RESULT**\n\n"
        content += f"🏏 {match.get('name', 'Match')}\n"
        content += f"📍 {match.get('venue', 'Unknown Venue')}\n\n"
        
        scores = match.get('scores', [])
        for score in scores:
            team = score.get('team', 'Team')
            runs = score.get('runs', 0)
            wickets = score.get('wickets', 0)
            overs = score.get('overs', 0)
            
            content += f"📊 {team}: {runs}/{wickets} ({overs} ov)\n"
        
        content += f"\n🎉 **{match.get('status', 'Match Completed')}**"
        
        return content
    
    async def _send_to_subscribers(self, subscribers: List[int], match_id: str, notification: Dict):
        """Send notification to all subscribers"""
        content = notification.get('content', '')
        notification_type = notification.get('type', 'update')
        
        for user_id in subscribers:
            try:
                # Check for duplicates
                if self.db.is_duplicate_notification(
                    user_id, match_id, content, DUPLICATE_THRESHOLD_MINUTES
                ):
                    continue
                
                # Send notification
                await self.bot.send_message(
                    chat_id=user_id,
                    text=content,
                    parse_mode='Markdown'
                )
                
                # Record notification
                self.db.add_notification(user_id, match_id, notification_type, content)
                
                # Rate limiting
                await asyncio.sleep(0.1)
                
            except TelegramError as e:
                logger.error(f"Failed to send notification to {user_id}: {str(e)}")
                
                # Handle blocked users
                if "blocked" in str(e).lower():
                    self.db.unsubscribe_from_match(user_id)
                    
            except Exception as e:
                logger.error(f"Unexpected error sending notification: {str(e)}")
    
    async def send_custom_notification(self, user_id: int, message: str):
        """Send custom notification to specific user"""
        try:
            await self.bot.send_message(
                chat_id=user_id,
                text=message,
                parse_mode='Markdown'
            )
            return True
        except Exception as e:
            logger.error(f"Failed to send custom notification: {str(e)}")
            return False
    
    def cleanup_old_notifications(self):
        """Clean up old notification records"""
        self.db.cleanup_old_data(days=7)
        logger.info("Notification cleanup completed")
