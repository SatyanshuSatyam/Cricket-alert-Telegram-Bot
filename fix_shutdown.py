#!/usr/bin/env python3
"""
Force Stop All Bot Processes
"""

import os
import signal
import psutil
import sys
from pathlib import Path

def find_bot_processes():
    """Find all Python processes running the bot"""
    bot_processes = []
    
    for proc in psutil.process_iter(['pid', 'name', 'cmdline']):
        try:
            if proc.info['name'] == 'python.exe' or proc.info['name'] == 'python':
                cmdline = proc.info['cmdline']
                if cmdline and any('run_bot.py' in arg or 'main.py' in arg for arg in cmdline):
                    bot_processes.append(proc)
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue
    
    return bot_processes

def force_stop_processes():
    """Force stop all bot processes"""
    processes = find_bot_processes()
    
    if not processes:
        print("✅ No bot processes found running")
        return
    
    print(f"🔍 Found {len(processes)} bot process(es)")
    
    for proc in processes:
        try:
            print(f"🛑 Stopping process PID: {proc.pid}")
            proc.terminate()
            proc.wait(timeout=5)
            print(f"✅ Process {proc.pid} stopped")
        except psutil.TimeoutExpired:
            print(f"⚡ Force killing process {proc.pid}")
            proc.kill()
        except Exception as e:
            print(f"❌ Error stopping process {proc.pid}: {e}")

def cleanup_files():
    """Clean up PID and lock files"""
    data_dir = Path("data")
    if data_dir.exists():
        for file in data_dir.glob("*.pid"):
            file.unlink(missing_ok=True)
            print(f"🧹 Removed {file}")
        for file in data_dir.glob("*.lock"):
            file.unlink(missing_ok=True)
            print(f"🧹 Removed {file}")

def main():
    """Main cleanup function"""
    print("🛑 Cricket Bot Force Shutdown")
    print("=" * 35)
    
    # Stop processes
    force_stop_processes()
    
    # Clean up files
    cleanup_files()
    
    print("\n✅ Cleanup completed!")
    print("💡 You can now start the bot with: python run_bot.py")

if __name__ == "__main__":
    try:
        import psutil
        main()
    except ImportError:
        print("❌ psutil package not found")
        print("📦 Installing psutil...")
        os.system(f"{sys.executable} -m pip install psutil")
        print("🔄 Please run this script again")
