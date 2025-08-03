import sqlite3
import logging
from typing import List, Dict, Optional, Tuple
from datetime import datetime, timedelta
from config import DATABASE_PATH

logger = logging.getLogger(__name__)

class Database:
    def __init__(self, db_path: str = DATABASE_PATH):
        self.db_path = db_path
        self.init_database()
    
    def init_database(self):
        """Initialize database tables"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                # Users table
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS users (
                        user_id INTEGER PRIMARY KEY,
                        username TEXT,
                        first_name TEXT,
                        last_name TEXT,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        is_active BOOLEAN DEFAULT 1
                    )
                ''')
                
                # Subscriptions table
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS subscriptions (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        user_id INTEGER,
                        match_id TEXT,
                        match_name TEXT,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        is_active BOOLEAN DEFAULT 1,
                        FOREIGN KEY (user_id) REFERENCES users (user_id)
                    )
                ''')
                
                # Notifications history
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS notifications (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        user_id INTEGER,
                        match_id TEXT,
                        notification_type TEXT,
                        content TEXT,
                        sent_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        FOREIGN KEY (user_id) REFERENCES users (user_id)
                    )
                ''')
                
                # Match cache
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS match_cache (
                        match_id TEXT PRIMARY KEY,
                        match_data TEXT,
                        last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                ''')
                
                conn.commit()
                logger.info("Database initialized successfully")
                
        except Exception as e:
            logger.error(f"Database initialization error: {str(e)}")
    
    def add_user(self, user_id: int, username: str = None, first_name: str = None, last_name: str = None):
        """Add or update user"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    INSERT OR REPLACE INTO users (user_id, username, first_name, last_name)
                    VALUES (?, ?, ?, ?)
                ''', (user_id, username, first_name, last_name))
                conn.commit()
                logger.info(f"User {user_id} added/updated")
        except Exception as e:
            logger.error(f"Error adding user: {str(e)}")
    
    def subscribe_to_match(self, user_id: int, match_id: str, match_name: str) -> bool:
        """Subscribe user to match notifications"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                # Check if already subscribed
                cursor.execute('''
                    SELECT id FROM subscriptions 
                    WHERE user_id = ? AND match_id = ? AND is_active = 1
                ''', (user_id, match_id))
                
                if cursor.fetchone():
                    return False  # Already subscribed
                
                cursor.execute('''
                    INSERT INTO subscriptions (user_id, match_id, match_name)
                    VALUES (?, ?, ?)
                ''', (user_id, match_id, match_name))
                conn.commit()
                logger.info(f"User {user_id} subscribed to match {match_id}")
                return True
                
        except Exception as e:
            logger.error(f"Error subscribing to match: {str(e)}")
            return False
    
    def unsubscribe_from_match(self, user_id: int, match_id: str = None) -> int:
        """Unsubscribe user from match(es)"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                if match_id:
                    cursor.execute('''
                        UPDATE subscriptions SET is_active = 0 
                        WHERE user_id = ? AND match_id = ?
                    ''', (user_id, match_id))
                else:
                    cursor.execute('''
                        UPDATE subscriptions SET is_active = 0 
                        WHERE user_id = ?
                    ''', (user_id,))
                
                affected_rows = cursor.rowcount
                conn.commit()
                logger.info(f"User {user_id} unsubscribed from {affected_rows} matches")
                return affected_rows
                
        except Exception as e:
            logger.error(f"Error unsubscribing: {str(e)}")
            return 0
    
    def get_user_subscriptions(self, user_id: int) -> List[Dict]:
        """Get user's active subscriptions"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    SELECT match_id, match_name, created_at 
                    FROM subscriptions 
                    WHERE user_id = ? AND is_active = 1
                    ORDER BY created_at DESC
                ''', (user_id,))
                
                subscriptions = []
                for row in cursor.fetchall():
                    subscriptions.append({
                        'match_id': row[0],
                        'match_name': row[1],
                        'created_at': row[2]
                    })
                
                return subscriptions
                
        except Exception as e:
            logger.error(f"Error getting subscriptions: {str(e)}")
            return []
    
    def get_match_subscribers(self, match_id: str) -> List[int]:
        """Get all subscribers for a match"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    SELECT DISTINCT user_id 
                    FROM subscriptions 
                    WHERE match_id = ? AND is_active = 1
                ''', (match_id,))
                
                return [row[0] for row in cursor.fetchall()]
                
        except Exception as e:
            logger.error(f"Error getting subscribers: {str(e)}")
            return []
    
    def add_notification(self, user_id: int, match_id: str, notification_type: str, content: str):
        """Add notification to history"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    INSERT INTO notifications (user_id, match_id, notification_type, content)
                    VALUES (?, ?, ?, ?)
                ''', (user_id, match_id, notification_type, content))
                conn.commit()
                
        except Exception as e:
            logger.error(f"Error adding notification: {str(e)}")
    
    def is_duplicate_notification(self, user_id: int, match_id: str, content: str, minutes: int = 30) -> bool:
        """Check if notification is duplicate within time window"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cutoff_time = datetime.now() - timedelta(minutes=minutes)
                
                cursor.execute('''
                    SELECT id FROM notifications 
                    WHERE user_id = ? AND match_id = ? AND content = ? 
                    AND sent_at > ?
                ''', (user_id, match_id, content, cutoff_time))
                
                return cursor.fetchone() is not None
                
        except Exception as e:
            logger.error(f"Error checking duplicate: {str(e)}")
            return False
    
    def cleanup_old_data(self, days: int = 7):
        """Clean up old notifications and inactive subscriptions"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cutoff_date = datetime.now() - timedelta(days=days)
                
                # Clean old notifications
                cursor.execute('''
                    DELETE FROM notifications 
                    WHERE sent_at < ?
                ''', (cutoff_date,))
                
                # Clean inactive subscriptions
                cursor.execute('''
                    DELETE FROM subscriptions 
                    WHERE is_active = 0 AND created_at < ?
                ''', (cutoff_date,))
                
                conn.commit()
                logger.info("Database cleanup completed")
                
        except Exception as e:
            logger.error(f"Error during cleanup: {str(e)}")
    
    def get_stats(self) -> Dict:
        """Get database statistics"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                stats = {}
                
                # Total users
                cursor.execute('SELECT COUNT(*) FROM users WHERE is_active = 1')
                stats['total_users'] = cursor.fetchone()[0]
                
                # Active subscriptions
                cursor.execute('SELECT COUNT(*) FROM subscriptions WHERE is_active = 1')
                stats['active_subscriptions'] = cursor.fetchone()[0]
                
                # Total notifications sent
                cursor.execute('SELECT COUNT(*) FROM notifications')
                stats['total_notifications'] = cursor.fetchone()[0]
                
                return stats
                
        except Exception as e:
            logger.error(f"Error getting stats: {str(e)}")
            return {}

    def get_all_subscribed_match_ids(self) -> List[str]:
        """Get all unique match IDs that have active subscriptions"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    SELECT DISTINCT match_id 
                    FROM subscriptions 
                    WHERE is_active = 1
                ''')
                
                return [row[0] for row in cursor.fetchall()]
                
        except Exception as e:
            logger.error(f"Error getting all subscribed match IDs: {str(e)}")
            return []
    
    def get_subscription_stats(self) -> Dict:
        """Get detailed subscription statistics"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                stats = {}
                
                # Total active subscriptions
                cursor.execute('SELECT COUNT(*) FROM subscriptions WHERE is_active = 1')
                stats['active_subscriptions'] = cursor.fetchone()[0]
                
                # Unique subscribed matches
                cursor.execute('SELECT COUNT(DISTINCT match_id) FROM subscriptions WHERE is_active = 1')
                stats['unique_matches'] = cursor.fetchone()[0]
                
                # Active users with subscriptions
                cursor.execute('SELECT COUNT(DISTINCT user_id) FROM subscriptions WHERE is_active = 1')
                stats['active_users'] = cursor.fetchone()[0]
                
                return stats
                
        except Exception as e:
            logger.error(f"Error getting subscription stats: {str(e)}")
            return {}
