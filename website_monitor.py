"""
Website Change Monitor - Core Engine
Monitors websites for changes and sends alerts
"""

import hashlib
import time
import requests
from datetime import datetime
from typing import Dict, List, Optional
import json
import os
from bs4 import BeautifulSoup
import re

class WebsiteMonitor:
    def __init__(self, storage_file="monitors.json"):
        self.storage_file = storage_file
        self.monitors = self.load_monitors()

    def load_monitors(self) -> Dict:
        """Load monitoring configurations from file"""
        if os.path.exists(self.storage_file):
            with open(self.storage_file, 'r') as f:
                return json.load(f)
        return {}

    def save_monitors(self):
        """Save monitoring configurations to file"""
        with open(self.storage_file, 'w') as f:
            json.dump(self.monitors, f, indent=2)

    def add_monitor(self, user_id: str, url: str, selector: Optional[str] = None,
                    check_interval: int = 300, alert_method: str = "discord"):
        """
        Add a new website to monitor

        Args:
            user_id: Unique user identifier
            url: Website URL to monitor
            selector: CSS selector to monitor specific element (optional)
            check_interval: How often to check in seconds (default 5 minutes)
            alert_method: discord, telegram, or email
        """
        monitor_id = hashlib.md5(f"{user_id}:{url}".encode()).hexdigest()

        self.monitors[monitor_id] = {
            "user_id": user_id,
            "url": url,
            "selector": selector,
            "check_interval": check_interval,
            "alert_method": alert_method,
            "last_check": None,
            "last_hash": None,
            "created_at": datetime.now().isoformat(),
            "is_active": True
        }

        self.save_monitors()
        return monitor_id

    def remove_monitor(self, monitor_id: str):
        """Remove a monitor"""
        if monitor_id in self.monitors:
            del self.monitors[monitor_id]
            self.save_monitors()
            return True
        return False

    def fetch_content(self, url: str, selector: Optional[str] = None) -> str:
        """Fetch website content"""
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }

        try:
            response = requests.get(url, headers=headers, timeout=10)
            response.raise_for_status()

            if selector:
                soup = BeautifulSoup(response.text, 'html.parser')
                element = soup.select_one(selector)
                return element.get_text(strip=True) if element else ""

            # Remove dynamic elements that change frequently
            soup = BeautifulSoup(response.text, 'html.parser')

            # Remove scripts, styles, and other dynamic elements
            for tag in soup(['script', 'style', 'meta', 'noscript']):
                tag.decompose()

            return soup.get_text(strip=True)

        except Exception as e:
            raise Exception(f"Failed to fetch {url}: {str(e)}")

    def compute_hash(self, content: str) -> str:
        """Compute hash of content for comparison"""
        # Normalize whitespace and compute hash
        normalized = re.sub(r'\s+', ' ', content).strip()
        return hashlib.sha256(normalized.encode()).hexdigest()

    def check_monitor(self, monitor_id: str) -> Optional[Dict]:
        """
        Check a specific monitor for changes

        Returns:
            Dict with change information if changed, None otherwise
        """
        monitor = self.monitors.get(monitor_id)
        if not monitor or not monitor['is_active']:
            return None

        try:
            content = self.fetch_content(monitor['url'], monitor['selector'])
            content_hash = self.compute_hash(content)

            # Update last check time
            monitor['last_check'] = datetime.now().isoformat()

            # Check if content changed
            if monitor['last_hash'] and monitor['last_hash'] != content_hash:
                change_info = {
                    "monitor_id": monitor_id,
                    "url": monitor['url'],
                    "user_id": monitor['user_id'],
                    "alert_method": monitor['alert_method'],
                    "changed_at": datetime.now().isoformat(),
                    "content_preview": content[:200] if len(content) > 200 else content
                }

                # Update hash
                monitor['last_hash'] = content_hash
                self.save_monitors()

                return change_info

            # First time checking - just store the hash
            if not monitor['last_hash']:
                monitor['last_hash'] = content_hash

            self.save_monitors()
            return None

        except Exception as e:
            print(f"Error checking monitor {monitor_id}: {e}")
            return None

    def check_all_monitors(self) -> List[Dict]:
        """Check all active monitors and return list of changes"""
        changes = []
        current_time = time.time()

        for monitor_id, monitor in self.monitors.items():
            if not monitor['is_active']:
                continue

            # Check if enough time has passed since last check
            if monitor['last_check']:
                last_check_time = datetime.fromisoformat(monitor['last_check']).timestamp()
                if current_time - last_check_time < monitor['check_interval']:
                    continue

            change = self.check_monitor(monitor_id)
            if change:
                changes.append(change)

        return changes

    def get_user_monitors(self, user_id: str) -> List[Dict]:
        """Get all monitors for a specific user"""
        user_monitors = []
        for monitor_id, monitor in self.monitors.items():
            if monitor['user_id'] == user_id:
                user_monitors.append({
                    "id": monitor_id,
                    **monitor
                })
        return user_monitors


if __name__ == "__main__":
    # Example usage
    monitor = WebsiteMonitor()

    # Add a monitor
    monitor_id = monitor.add_monitor(
        user_id="test_user",
        url="https://example.com",
        check_interval=60,  # Check every minute
        alert_method="discord"
    )

    print(f"Created monitor: {monitor_id}")
    print("Monitoring started. Press Ctrl+C to stop.")

    # Run monitoring loop
    try:
        while True:
            changes = monitor.check_all_monitors()
            for change in changes:
                print(f"\n🚨 CHANGE DETECTED!")
                print(f"URL: {change['url']}")
                print(f"Preview: {change['content_preview']}")

            time.sleep(10)  # Check every 10 seconds
    except KeyboardInterrupt:
        print("\nMonitoring stopped.")
