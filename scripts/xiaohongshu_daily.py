#!/usr/bin/env python3
"""
Xiaohongshu 3-Posts/Day Operations Daemon
Runs the automated AI hotspot search at precise times: 08:30, 14:00, 19:30
"""

import time
import subprocess
import os
import schedule
from datetime import datetime

def job():
    print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] ⏰ Triggering scheduled AI Hotspot Search...")
    workspace = '/mnt/sda/liangqiushi/.openclaw/workspace'
    script_path = f"{workspace}/scripts/ai_hotspot_search.py"
    log_path = f"{workspace}/logs/ai_hotspot_search.log"
    
    # Ensure log directory exists
    os.makedirs(os.path.dirname(log_path), exist_ok=True)
    
    # Run the hot topic search
    try:
        with open(log_path, 'a') as log_file:
            subprocess.Popen(['python3', script_path], stdout=log_file, stderr=subprocess.STDOUT)
        print("✅ Background search process triggered successfully.")
    except Exception as e:
        print(f"❌ Failed to trigger search process: {e}")

def main():
    print("=" * 60)
    print("🚀 Starting Xiaohongshu Auto-Publish Daily Daemon")
    print("=" * 60)
    print("Scheduled times: 08:30 (Morning), 14:00 (Afternoon), 19:30 (Evening)")
    print("Listening patiently in the background...\n")
    
    schedule.every().day.at("08:30").do(job)
    schedule.every().day.at("14:00").do(job)
    schedule.every().day.at("19:30").do(job)
    
    # Keep the script running
    while True:
        schedule.run_pending()
        time.sleep(30)

if __name__ == "__main__":
    main()