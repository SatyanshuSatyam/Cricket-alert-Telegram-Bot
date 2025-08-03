"""
Bot Manager - Handles single instance enforcement and graceful shutdown
"""

import os
import sys
import time
import signal
import logging
from pathlib import Path
from typing import Optional

logger = logging.getLogger(__name__)

class BotManager:
    def __init__(self, bot_name: str = "cricket_bot"):
        self.bot_name = bot_name
        self.pid_file = Path(f"data/{bot_name}.pid")
        self.lock_file = Path(f"data/{bot_name}.lock")
        self.current_pid = os.getpid()
        
    def is_bot_running(self) -> bool:
        """Check if another instance of the bot is running"""
        try:
            if not self.pid_file.exists():
                return False
                
            with open(self.pid_file, 'r') as f:
                pid = int(f.read().strip())
            
            # Check if process is actually running
            try:
                os.kill(pid, 0)  # Doesn't actually kill, just checks if process exists
                return True
            except OSError:
                # Process doesn't exist, remove stale PID file
                self.pid_file.unlink(missing_ok=True)
                return False
                
        except (ValueError, FileNotFoundError):
            return False
    
    def create_pid_file(self):
        """Create PID file for current instance"""
        try:
            # Ensure data directory exists
            self.pid_file.parent.mkdir(exist_ok=True)
            
            with open(self.pid_file, 'w') as f:
                f.write(str(self.current_pid))
            
            logger.info(f"Created PID file: {self.pid_file}")
            
        except Exception as e:
            logger.error(f"Failed to create PID file: {e}")
    
    def remove_pid_file(self):
        """Remove PID file"""
        try:
            self.pid_file.unlink(missing_ok=True)
            self.lock_file.unlink(missing_ok=True)
            logger.info("Removed PID and lock files")
        except Exception as e:
            logger.error(f"Failed to remove PID file: {e}")
    
    def stop_existing_bot(self) -> bool:
        """Stop existing bot instance"""
        try:
            if not self.pid_file.exists():
                return True
                
            with open(self.pid_file, 'r') as f:
                pid = int(f.read().strip())
            
            print(f"🛑 Stopping existing bot instance (PID: {pid})...")
            
            # Try graceful shutdown first
            try:
                os.kill(pid, signal.SIGTERM)
                time.sleep(3)  # Wait for graceful shutdown
                
                # Check if still running
                try:
                    os.kill(pid, 0)
                    # Still running, force kill
                    os.kill(pid, signal.SIGKILL)
                    time.sleep(1)
                except OSError:
                    pass  # Process stopped
                    
            except OSError:
                pass  # Process already stopped
            
            # Clean up files
            self.remove_pid_file()
            print("✅ Existing bot instance stopped")
            return True
            
        except Exception as e:
            logger.error(f"Failed to stop existing bot: {e}")
            return False
    
    def ensure_single_instance(self, force_stop: bool = False) -> bool:
        """Ensure only one instance is running"""
        if self.is_bot_running():
            if force_stop:
                return self.stop_existing_bot()
            else:
                return False
        return True
