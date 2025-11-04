"""
Alert Notification System
Sends alerts via Discord, Telegram, and Email
"""

import os
import requests
from typing import Dict, Optional
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart


class Notifier:
    def __init__(self):
        # Load credentials from environment variables
        self.discord_webhooks = {}  # user_id -> webhook_url
        self.telegram_bot_token = os.getenv('TELEGRAM_BOT_TOKEN')
        self.telegram_chat_ids = {}  # user_id -> chat_id

        # Email config
        self.smtp_server = os.getenv('SMTP_SERVER', 'smtp.gmail.com')
        self.smtp_port = int(os.getenv('SMTP_PORT', 587))
        self.email_address = os.getenv('EMAIL_ADDRESS')
        self.email_password = os.getenv('EMAIL_PASSWORD')
        self.user_emails = {}  # user_id -> email

    def set_discord_webhook(self, user_id: str, webhook_url: str):
        """Set Discord webhook URL for a user"""
        self.discord_webhooks[user_id] = webhook_url

    def set_telegram_chat(self, user_id: str, chat_id: str):
        """Set Telegram chat ID for a user"""
        self.telegram_chat_ids[user_id] = chat_id

    def set_user_email(self, user_id: str, email: str):
        """Set email address for a user"""
        self.user_emails[user_id] = email

    def send_discord(self, webhook_url: str, title: str, message: str, url: str) -> bool:
        """Send Discord notification via webhook"""
        try:
            payload = {
                "embeds": [{
                    "title": "🚨 Website Change Detected!",
                    "description": title,
                    "color": 0xff0000,  # Red color
                    "fields": [
                        {
                            "name": "URL",
                            "value": f"[Click here]({url})",
                            "inline": False
                        },
                        {
                            "name": "Preview",
                            "value": message[:1000],  # Discord field limit
                            "inline": False
                        }
                    ],
                    "footer": {
                        "text": "WebMonitor Alert System"
                    }
                }]
            }

            response = requests.post(webhook_url, json=payload, timeout=10)
            return response.status_code == 204

        except Exception as e:
            print(f"Discord notification failed: {e}")
            return False

    def send_telegram(self, chat_id: str, title: str, message: str, url: str) -> bool:
        """Send Telegram notification"""
        if not self.telegram_bot_token:
            print("Telegram bot token not configured")
            return False

        try:
            text = f"🚨 *Website Change Detected!*\n\n"
            text += f"*{title}*\n\n"
            text += f"🔗 URL: {url}\n\n"
            text += f"Preview: {message[:500]}"

            api_url = f"https://api.telegram.org/bot{self.telegram_bot_token}/sendMessage"
            payload = {
                "chat_id": chat_id,
                "text": text,
                "parse_mode": "Markdown",
                "disable_web_page_preview": False
            }

            response = requests.post(api_url, json=payload, timeout=10)
            return response.status_code == 200

        except Exception as e:
            print(f"Telegram notification failed: {e}")
            return False

    def send_email(self, to_email: str, title: str, message: str, url: str) -> bool:
        """Send email notification"""
        if not self.email_address or not self.email_password:
            print("Email credentials not configured")
            return False

        try:
            msg = MIMEMultipart('alternative')
            msg['Subject'] = '🚨 Website Change Detected!'
            msg['From'] = self.email_address
            msg['To'] = to_email

            # Create HTML email
            html = f"""
            <html>
            <head>
                <style>
                    body {{ font-family: Arial, sans-serif; }}
                    .container {{ max-width: 600px; margin: 0 auto; padding: 20px; }}
                    .header {{ background-color: #ff4444; color: white; padding: 15px; border-radius: 5px; }}
                    .content {{ padding: 20px; background-color: #f5f5f5; margin-top: 10px; border-radius: 5px; }}
                    .url {{ word-break: break-all; }}
                    .button {{ background-color: #4CAF50; color: white; padding: 10px 20px; text-decoration: none; border-radius: 5px; display: inline-block; margin-top: 10px; }}
                </style>
            </head>
            <body>
                <div class="container">
                    <div class="header">
                        <h2>🚨 Website Change Detected!</h2>
                    </div>
                    <div class="content">
                        <h3>{title}</h3>
                        <p><strong>URL:</strong> <span class="url">{url}</span></p>
                        <p><strong>Preview:</strong></p>
                        <p>{message[:500]}</p>
                        <a href="{url}" class="button">Visit Website</a>
                    </div>
                    <p style="text-align: center; color: #888; margin-top: 20px;">
                        WebMonitor Alert System
                    </p>
                </div>
            </body>
            </html>
            """

            msg.attach(MIMEText(html, 'html'))

            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                server.starttls()
                server.login(self.email_address, self.email_password)
                server.send_message(msg)

            return True

        except Exception as e:
            print(f"Email notification failed: {e}")
            return False

    def send_alert(self, change_info: Dict) -> bool:
        """
        Send alert based on user's preferred method

        Args:
            change_info: Dictionary containing change information
        """
        user_id = change_info['user_id']
        alert_method = change_info['alert_method']
        url = change_info['url']
        title = f"Change detected on monitored website"
        message = change_info.get('content_preview', 'Content has changed')

        if alert_method == 'discord' and user_id in self.discord_webhooks:
            return self.send_discord(
                self.discord_webhooks[user_id],
                title,
                message,
                url
            )

        elif alert_method == 'telegram' and user_id in self.telegram_chat_ids:
            return self.send_telegram(
                self.telegram_chat_ids[user_id],
                title,
                message,
                url
            )

        elif alert_method == 'email' and user_id in self.user_emails:
            return self.send_email(
                self.user_emails[user_id],
                title,
                message,
                url
            )

        else:
            print(f"No notification method configured for user {user_id}")
            return False


if __name__ == "__main__":
    # Test notifier
    notifier = Notifier()

    # Example: Test Discord webhook
    # notifier.set_discord_webhook("test_user", "YOUR_DISCORD_WEBHOOK_URL")

    # Test alert
    test_change = {
        "user_id": "test_user",
        "url": "https://example.com",
        "alert_method": "discord",
        "content_preview": "This is a test alert message",
        "changed_at": "2025-01-15T10:00:00"
    }

    # notifier.send_alert(test_change)
    print("Notifier configured and ready!")
