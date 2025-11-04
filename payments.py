"""
Stripe Payment Integration
Handle subscription payments via Stripe
"""

import os
import stripe
from flask import jsonify, request, redirect

# Initialize Stripe
stripe.api_key = os.getenv('STRIPE_SECRET_KEY')

# Pricing tiers in cents
PRICING = {
    'basic': {
        'price': 500,  # $5
        'name': 'Basic Plan',
        'monitors': 10
    },
    'pro': {
        'price': 1000,  # $10
        'name': 'Pro Plan',
        'monitors': 50
    },
    'unlimited': {
        'price': 2000,  # $20
        'name': 'Unlimited Plan',
        'monitors': 999
    }
}


class PaymentProcessor:
    def __init__(self):
        self.stripe = stripe

    def create_checkout_session(self, tier, user_id, success_url, cancel_url):
        """
        Create a Stripe checkout session for subscription

        Args:
            tier: Subscription tier (basic, pro, unlimited)
            user_id: User identifier
            success_url: URL to redirect on success
            cancel_url: URL to redirect on cancel
        """
        if tier not in PRICING:
            raise ValueError(f"Invalid tier: {tier}")

        try:
            # Create a checkout session
            session = stripe.checkout.Session.create(
                payment_method_types=['card'],
                line_items=[{
                    'price_data': {
                        'currency': 'usd',
                        'product_data': {
                            'name': PRICING[tier]['name'],
                            'description': f"{PRICING[tier]['monitors']} monitors included"
                        },
                        'unit_amount': PRICING[tier]['price'],
                        'recurring': {
                            'interval': 'month'
                        }
                    },
                    'quantity': 1,
                }],
                mode='subscription',
                success_url=success_url,
                cancel_url=cancel_url,
                client_reference_id=user_id,
                metadata={
                    'user_id': user_id,
                    'tier': tier
                }
            )

            return session.id, session.url

        except Exception as e:
            raise Exception(f"Failed to create checkout session: {str(e)}")

    def handle_webhook(self, payload, sig_header):
        """
        Handle Stripe webhook events

        Args:
            payload: Raw request body
            sig_header: Stripe signature header
        """
        webhook_secret = os.getenv('STRIPE_WEBHOOK_SECRET')

        try:
            event = stripe.Webhook.construct_event(
                payload, sig_header, webhook_secret
            )
        except ValueError as e:
            raise ValueError("Invalid payload")
        except stripe.error.SignatureVerificationError as e:
            raise ValueError("Invalid signature")

        # Handle the event
        if event['type'] == 'checkout.session.completed':
            session = event['data']['object']
            user_id = session['metadata']['user_id']
            tier = session['metadata']['tier']

            # Update user's subscription
            return {
                'user_id': user_id,
                'tier': tier,
                'status': 'active'
            }

        elif event['type'] == 'customer.subscription.deleted':
            subscription = event['data']['object']
            # Downgrade user to free tier
            return {
                'user_id': subscription['metadata'].get('user_id'),
                'tier': 'free',
                'status': 'cancelled'
            }

        return None

    def create_customer_portal_session(self, customer_id, return_url):
        """
        Create a customer portal session for managing subscription

        Args:
            customer_id: Stripe customer ID
            return_url: URL to return to after portal session
        """
        try:
            session = stripe.billing_portal.Session.create(
                customer=customer_id,
                return_url=return_url,
            )
            return session.url
        except Exception as e:
            raise Exception(f"Failed to create portal session: {str(e)}")


# Flask route handlers for payment integration
def register_payment_routes(app, payment_processor, users_db, save_users_func):
    """
    Register payment-related routes with Flask app

    Args:
        app: Flask application
        payment_processor: PaymentProcessor instance
        users_db: User database dictionary
        save_users_func: Function to save users to storage
    """

    @app.route('/create-checkout-session/<tier>')
    def create_checkout_session(tier):
        """Create Stripe checkout session"""
        if 'user_id' not in request.args and 'user_id' not in session:
            return redirect('/login')

        user_id = session.get('user_id') or request.args.get('user_id')

        try:
            session_id, checkout_url = payment_processor.create_checkout_session(
                tier=tier,
                user_id=user_id,
                success_url=request.url_root + 'payment-success',
                cancel_url=request.url_root + 'pricing'
            )

            return redirect(checkout_url)

        except Exception as e:
            return jsonify({'error': str(e)}), 400

    @app.route('/payment-success')
    def payment_success():
        """Handle successful payment"""
        return render_template('payment_success.html')

    @app.route('/webhook', methods=['POST'])
    def webhook():
        """Handle Stripe webhooks"""
        payload = request.data
        sig_header = request.headers.get('Stripe-Signature')

        try:
            result = payment_processor.handle_webhook(payload, sig_header)

            if result:
                user_id = result['user_id']
                tier = result['tier']

                # Update user in database
                if user_id in users_db:
                    users_db[user_id]['tier'] = tier
                    save_users_func()

            return jsonify({'status': 'success'})

        except ValueError as e:
            return jsonify({'error': str(e)}), 400


# Example usage in app.py:
# from payments import PaymentProcessor, register_payment_routes
# payment_processor = PaymentProcessor()
# register_payment_routes(app, payment_processor, users_db, save_users)


if __name__ == "__main__":
    print("Stripe Payment Integration Module")
    print("To use:")
    print("1. Set STRIPE_SECRET_KEY environment variable")
    print("2. Set STRIPE_WEBHOOK_SECRET environment variable")
    print("3. Import and register routes in your Flask app")
