"""
WebMonitor - Flask Web Dashboard
Simple web interface for managing website monitors
"""

from flask import Flask, render_template, request, jsonify, session, redirect, url_for
import os
import secrets
from datetime import datetime
import threading
import time
from website_monitor import WebsiteMonitor
from notifier import Notifier
import json

app = Flask(__name__)
app.secret_key = os.getenv('SECRET_KEY', secrets.token_hex(32))

# Initialize monitor and notifier
monitor = WebsiteMonitor()
notifier = Notifier()

# In-memory user database (replace with real DB in production)
users_db = {}
if os.path.exists('users.json'):
    with open('users.json', 'r') as f:
        users_db = json.load(f)


def save_users():
    """Save users to file"""
    with open('users.json', 'w') as f:
        json.dump(users_db, f, indent=2)


def monitoring_loop():
    """Background thread for checking monitors"""
    while True:
        try:
            changes = monitor.check_all_monitors()
            for change in changes:
                print(f"Change detected: {change['url']}")
                notifier.send_alert(change)
        except Exception as e:
            print(f"Error in monitoring loop: {e}")

        time.sleep(10)  # Check every 10 seconds


# Start monitoring thread
monitor_thread = threading.Thread(target=monitoring_loop, daemon=True)
monitor_thread.start()


@app.route('/')
def index():
    """Homepage"""
    if 'user_id' not in session:
        return render_template('landing.html')
    return redirect(url_for('dashboard'))


@app.route('/login', methods=['GET', 'POST'])
def login():
    """Login/Register page"""
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')

        if not email or not password:
            return render_template('login.html', error="Email and password required")

        # Check if user exists
        if email in users_db:
            if users_db[email]['password'] == password:
                session['user_id'] = email
                session['tier'] = users_db[email].get('tier', 'free')
                return redirect(url_for('dashboard'))
            else:
                return render_template('login.html', error="Invalid password")
        else:
            # Create new user
            users_db[email] = {
                'password': password,
                'tier': 'free',
                'created_at': datetime.now().isoformat(),
                'discord_webhook': None,
                'telegram_chat_id': None
            }
            save_users()
            session['user_id'] = email
            session['tier'] = 'free'
            return redirect(url_for('dashboard'))

    return render_template('login.html')


@app.route('/logout')
def logout():
    """Logout user"""
    session.clear()
    return redirect(url_for('index'))


@app.route('/dashboard')
def dashboard():
    """User dashboard"""
    if 'user_id' not in session:
        return redirect(url_for('login'))

    user_id = session['user_id']
    user_monitors = monitor.get_user_monitors(user_id)
    tier = session.get('tier', 'free')

    # Monitor limits based on tier
    limits = {
        'free': 3,
        'basic': 10,
        'pro': 50,
        'unlimited': 999
    }

    return render_template('dashboard.html',
                         monitors=user_monitors,
                         tier=tier,
                         monitor_limit=limits.get(tier, 3),
                         monitor_count=len(user_monitors))


@app.route('/api/monitors', methods=['GET', 'POST', 'DELETE'])
def api_monitors():
    """API endpoint for managing monitors"""
    if 'user_id' not in session:
        return jsonify({'error': 'Not authenticated'}), 401

    user_id = session['user_id']

    if request.method == 'GET':
        # Get all monitors for user
        user_monitors = monitor.get_user_monitors(user_id)
        return jsonify({'monitors': user_monitors})

    elif request.method == 'POST':
        # Create new monitor
        data = request.json
        url = data.get('url')
        selector = data.get('selector')
        check_interval = int(data.get('check_interval', 300))
        alert_method = data.get('alert_method', 'discord')

        if not url:
            return jsonify({'error': 'URL required'}), 400

        # Check tier limits
        user_monitors = monitor.get_user_monitors(user_id)
        tier = session.get('tier', 'free')
        limits = {'free': 3, 'basic': 10, 'pro': 50, 'unlimited': 999}

        if len(user_monitors) >= limits.get(tier, 3):
            return jsonify({'error': 'Monitor limit reached. Upgrade to add more.'}), 403

        monitor_id = monitor.add_monitor(user_id, url, selector, check_interval, alert_method)

        return jsonify({
            'success': True,
            'monitor_id': monitor_id,
            'message': 'Monitor created successfully'
        })

    elif request.method == 'DELETE':
        # Delete monitor
        monitor_id = request.json.get('monitor_id')
        if not monitor_id:
            return jsonify({'error': 'Monitor ID required'}), 400

        success = monitor.remove_monitor(monitor_id)
        if success:
            return jsonify({'success': True, 'message': 'Monitor deleted'})
        else:
            return jsonify({'error': 'Monitor not found'}), 404


@app.route('/settings', methods=['GET', 'POST'])
def settings():
    """User settings page"""
    if 'user_id' not in session:
        return redirect(url_for('login'))

    user_id = session['user_id']

    if request.method == 'POST':
        # Update notification settings
        discord_webhook = request.form.get('discord_webhook')
        telegram_chat_id = request.form.get('telegram_chat_id')

        if discord_webhook:
            notifier.set_discord_webhook(user_id, discord_webhook)
            users_db[user_id]['discord_webhook'] = discord_webhook

        if telegram_chat_id:
            notifier.set_telegram_chat(user_id, telegram_chat_id)
            users_db[user_id]['telegram_chat_id'] = telegram_chat_id

        notifier.set_user_email(user_id, user_id)  # Email is same as user_id
        save_users()

        return render_template('settings.html',
                             success="Settings saved successfully",
                             user=users_db[user_id])

    return render_template('settings.html', user=users_db[user_id])


@app.route('/pricing')
def pricing():
    """Pricing page"""
    return render_template('pricing.html')


@app.route('/upgrade/<tier>')
def upgrade(tier):
    """Upgrade user to paid tier"""
    if 'user_id' not in session:
        return redirect(url_for('login'))

    # In production, integrate with Stripe here
    # For now, just upgrade them directly

    user_id = session['user_id']
    users_db[user_id]['tier'] = tier
    session['tier'] = tier
    save_users()

    return redirect(url_for('dashboard'))


if __name__ == '__main__':
    # Create templates directory if it doesn't exist
    os.makedirs('templates', exist_ok=True)

    print("🚀 WebMonitor starting...")
    print("📊 Dashboard: http://localhost:5000")
    print("💰 Pricing tiers:")
    print("   - Free: 3 monitors, $0/month")
    print("   - Basic: 10 monitors, $5/month")
    print("   - Pro: 50 monitors, $10/month")
    print("   - Unlimited: Unlimited monitors, $20/month")

    app.run(debug=True, host='0.0.0.0', port=5000)
