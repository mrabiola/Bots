# WebMonitor - Quick Start Guide

## Get Running in 5 Minutes

### Step 1: Install Dependencies

```bash
cd /home/user/Bots
pip install Flask requests beautifulsoup4 stripe gunicorn python-dotenv
```

### Step 2: Set Up Environment

```bash
# Copy the example environment file
cp .env.example .env

# Edit with your favorite editor
nano .env  # or vim, code, etc.
```

**Minimum required in .env:**
```
SECRET_KEY=any-random-string-here-make-it-long
```

### Step 3: Run the App

**Option A: Using the startup script**
```bash
./start_webmonitor.sh
```

**Option B: Run directly**
```bash
python3 app.py
```

### Step 4: Access the Dashboard

Open your browser and go to:
```
http://localhost:5000
```

### Step 5: Create an Account

1. Click "Login"
2. Enter any email and password
3. You'll automatically be signed up!

### Step 6: Set Up Notifications (Optional)

#### Discord Webhook:
1. Go to your Discord server settings
2. Integrations → Webhooks → New Webhook
3. Copy the webhook URL
4. Paste it in WebMonitor Settings

#### Telegram:
1. Message @userinfobot on Telegram
2. Copy your Chat ID
3. Paste it in WebMonitor Settings

### Step 7: Add Your First Monitor

1. Go to Dashboard
2. Fill in the URL you want to monitor
3. Choose check interval
4. Select notification method
5. Click "Add Monitor"

**Done!** You'll now get alerts when that website changes.

## Testing Your Monitor

To test if it's working:
1. Add a monitor for a website you control
2. Change something on that website
3. Wait for the check interval
4. You should receive an alert!

## Making Money (Important!)

### Set Up Stripe (Required for payments)

1. **Create Stripe Account**
   - Go to https://stripe.com
   - Sign up (takes 5 minutes)

2. **Get Your API Keys**
   - Dashboard → Developers → API Keys
   - Copy "Secret key" (starts with `sk_test_`)
   - Add to your `.env` file:
     ```
     STRIPE_SECRET_KEY=sk_test_your_key_here
     ```

3. **Set Up Webhook**
   - Dashboard → Developers → Webhooks
   - Add endpoint: `https://your-domain.com/webhook`
   - Select events: `checkout.session.completed`
   - Copy webhook secret to `.env`:
     ```
     STRIPE_WEBHOOK_SECRET=whsec_your_secret_here
     ```

4. **Test in Test Mode**
   - Use test API keys for development
   - Test card number: `4242 4242 4242 4242`
   - Any future expiry date

5. **Go Live When Ready**
   - Complete Stripe onboarding
   - Switch to live API keys
   - Start accepting real payments!

## Deploying to Production

### Free/Cheap Options:

**Heroku (Easiest)**
```bash
# Install Heroku CLI first
heroku create your-app-name
heroku config:set SECRET_KEY=your-secret-key
git push heroku main
```

**Railway.app**
- Connect GitHub repo
- Set environment variables
- Deploy with one click
- Free tier available

**Render.com**
- Connect GitHub repo
- Set environment variables
- Free tier available

**DigitalOcean App Platform**
- $5/month
- Connect GitHub
- Auto-deploy on push

## Getting Your First Customers

### Week 1 Strategy:

**Day 1-2: Reddit Posts**
Post in these subreddits:
- r/SideProject
- r/Flipping
- r/beermoney

**Template:**
```
I built a tool that alerts you when websites change.
Perfect for tracking restocks and price drops.
Free tier available - would love feedback!
[link to your site]
```

**Day 3-4: Discord/Telegram**
- Join dropshipping communities
- Offer free trials to group admins
- Word of mouth spreads fast

**Day 5-7: Product Hunt**
- Launch on Product Hunt
- Can get 50-100 signups in one day
- Free marketing

### Pricing Strategy:

Start with these prices:
- **Free**: 3 monitors (to build userbase)
- **Basic**: $5/mo for 10 monitors
- **Pro**: $10/mo for 50 monitors

**You only need 2-4 paying customers to hit $20/day!**

## Common Issues

**Port 5000 already in use?**
```bash
# Change port in app.py last line:
app.run(debug=True, host='0.0.0.0', port=8080)
```

**Notifications not working?**
- Check your webhook/token is correct
- Make sure you saved settings
- Test with a simple URL first

**Website not detecting changes?**
- Some websites block scrapers
- Try adding a longer check interval
- May need to add CSS selector

## Next Steps

1. ✅ Get app running locally
2. ✅ Test with a few monitors
3. ✅ Set up Stripe account
4. ✅ Deploy to production
5. ✅ Post on Reddit for first users
6. ✅ Get your first paying customer
7. ✅ Reach $20/day!

## Need Help?

Check the full README: `WEBMONITOR_README.md`

---

**Remember:** Focus on finding those first 2-4 paying customers. The technical part is done - now it's about marketing and customer acquisition!

Good luck! 🚀💰
