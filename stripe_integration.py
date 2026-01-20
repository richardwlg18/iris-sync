"""
Iris-Sync Stripe Payment Integration
Handles credit purchases and premium subscriptions
"""

import stripe
import os
from flask import jsonify, request
from datetime import datetime, timedelta
from functools import wraps

# Initialize Stripe
stripe.api_key = os.environ.get('STRIPE_SECRET_KEY', 'sk_test_your_key_here')
STRIPE_WEBHOOK_SECRET = os.environ.get('STRIPE_WEBHOOK_SECRET', 'whsec_your_webhook_secret')

# Price IDs (create these in Stripe Dashboard)
PRICE_IDS = {
    'basic': os.environ.get('STRIPE_PRICE_BASIC', 'price_basic_10_credits'),
    'popular': os.environ.get('STRIPE_PRICE_POPULAR', 'price_popular_25_credits'),
    'best': os.environ.get('STRIPE_PRICE_BEST', 'price_best_50_credits'),
    'ultimate': os.environ.get('STRIPE_PRICE_ULTIMATE', 'price_ultimate_100_credits'),
    'premium_monthly': os.environ.get('STRIPE_PRICE_PREMIUM', 'price_premium_monthly')
}

# Package details
CREDIT_PACKAGES = {
    'basic': {'credits': 10, 'price': 4.99, 'name': 'Basic Package'},
    'popular': {'credits': 25, 'price': 9.99, 'name': 'Popular Package'},
    'best': {'credits': 50, 'price': 16.99, 'name': 'Best Deal Package'},
    'ultimate': {'credits': 100, 'price': 29.99, 'name': 'Ultimate Package'}
}

PREMIUM_PRICE = 9.99


class StripePaymentProcessor:
    """Handles all Stripe payment operations"""
    
    @staticmethod
    def create_checkout_session(package_type, user_id, user_email, success_url, cancel_url):
        """
        Create a Stripe Checkout session for credit purchase
        
        Args:
            package_type: Type of package (basic, popular, best, ultimate)
            user_id: User ID for metadata
            user_email: User's email
            success_url: URL to redirect after successful payment
            cancel_url: URL to redirect after cancelled payment
            
        Returns:
            dict: Session data with checkout URL
        """
        try:
            package = CREDIT_PACKAGES.get(package_type)
            if not package:
                return {'error': 'Invalid package type'}
            
            # Create Stripe Checkout Session
            session = stripe.checkout.Session.create(
                payment_method_types=['card'],
                line_items=[{
                    'price_data': {
                        'currency': 'usd',
                        'product_data': {
                            'name': f"Iris-Sync {package['name']}",
                            'description': f"{package['credits']} Bio-Photonic Credits",
                            'images': ['https://your-domain.com/images/credits-icon.png'],
                        },
                        'unit_amount': int(package['price'] * 100),  # Convert to cents
                    },
                    'quantity': 1,
                }],
                mode='payment',
                success_url=success_url,
                cancel_url=cancel_url,
                customer_email=user_email,
                metadata={
                    'user_id': user_id,
                    'package_type': package_type,
                    'credits': package['credits'],
                    'type': 'credit_purchase'
                }
            )
            
            return {
                'success': True,
                'session_id': session.id,
                'checkout_url': session.url
            }
            
        except stripe.error.StripeError as e:
            return {'error': str(e)}
    
    @staticmethod
    def create_premium_subscription(user_id, user_email, success_url, cancel_url):
        """
        Create a Stripe Checkout session for premium subscription
        
        Args:
            user_id: User ID for metadata
            user_email: User's email
            success_url: URL to redirect after successful payment
            cancel_url: URL to redirect after cancelled payment
            
        Returns:
            dict: Session data with checkout URL
        """
        try:
            # Create Stripe Checkout Session for subscription
            session = stripe.checkout.Session.create(
                payment_method_types=['card'],
                line_items=[{
                    'price_data': {
                        'currency': 'usd',
                        'product_data': {
                            'name': 'Iris-Sync Premium',
                            'description': 'Unlimited scans, Sync Mode, 90-day history',
                            'images': ['https://your-domain.com/images/premium-badge.png'],
                        },
                        'unit_amount': int(PREMIUM_PRICE * 100),  # Convert to cents
                        'recurring': {
                            'interval': 'month',
                            'interval_count': 1,
                        },
                    },
                    'quantity': 1,
                }],
                mode='subscription',
                success_url=success_url,
                cancel_url=cancel_url,
                customer_email=user_email,
                metadata={
                    'user_id': user_id,
                    'type': 'premium_subscription'
                }
            )
            
            return {
                'success': True,
                'session_id': session.id,
                'checkout_url': session.url
            }
            
        except stripe.error.StripeError as e:
            return {'error': str(e)}
    
    @staticmethod
    def cancel_subscription(subscription_id):
        """
        Cancel a Stripe subscription
        
        Args:
            subscription_id: Stripe subscription ID
            
        Returns:
            dict: Cancellation status
        """
        try:
            subscription = stripe.Subscription.modify(
                subscription_id,
                cancel_at_period_end=True
            )
            
            return {
                'success': True,
                'message': 'Subscription will cancel at period end',
                'cancel_at': subscription.cancel_at
            }
            
        except stripe.error.StripeError as e:
            return {'error': str(e)}
    
    @staticmethod
    def get_customer_portal_link(customer_id, return_url):
        """
        Create a link to Stripe Customer Portal for managing subscriptions
        
        Args:
            customer_id: Stripe customer ID
            return_url: URL to return to after portal session
            
        Returns:
            dict: Portal session URL
        """
        try:
            session = stripe.billing_portal.Session.create(
                customer=customer_id,
                return_url=return_url,
            )
            
            return {
                'success': True,
                'portal_url': session.url
            }
            
        except stripe.error.StripeError as e:
            return {'error': str(e)}
    
    @staticmethod
    def verify_webhook_signature(payload, sig_header):
        """
        Verify Stripe webhook signature
        
        Args:
            payload: Raw request body
            sig_header: Stripe signature header
            
        Returns:
            dict: Event object if valid, error if invalid
        """
        try:
            event = stripe.Webhook.construct_event(
                payload, sig_header, STRIPE_WEBHOOK_SECRET
            )
            return {'success': True, 'event': event}
            
        except ValueError:
            return {'error': 'Invalid payload'}
        except stripe.error.SignatureVerificationError:
            return {'error': 'Invalid signature'}
    
    @staticmethod
    def get_payment_intent(payment_intent_id):
        """Get payment intent details"""
        try:
            intent = stripe.PaymentIntent.retrieve(payment_intent_id)
            return {'success': True, 'intent': intent}
        except stripe.error.StripeError as e:
            return {'error': str(e)}
    
    @staticmethod
    def refund_payment(payment_intent_id, amount=None):
        """
        Refund a payment
        
        Args:
            payment_intent_id: Payment intent to refund
            amount: Amount in cents (None = full refund)
            
        Returns:
            dict: Refund status
        """
        try:
            refund_params = {'payment_intent': payment_intent_id}
            if amount:
                refund_params['amount'] = amount
            
            refund = stripe.Refund.create(**refund_params)
            
            return {
                'success': True,
                'refund_id': refund.id,
                'amount': refund.amount / 100,
                'status': refund.status
            }
            
        except stripe.error.StripeError as e:
            return {'error': str(e)}


# ============================================================================
# WEBHOOK HANDLERS
# ============================================================================

class WebhookHandlers:
    """Process Stripe webhook events"""
    
    @staticmethod
    def handle_checkout_completed(session, db):
        """
        Handle successful checkout completion
        
        Process credit purchases or premium subscriptions
        """
        user_id = session['metadata']['user_id']
        event_type = session['metadata']['type']
        
        if event_type == 'credit_purchase':
            # Credit purchase
            package_type = session['metadata']['package_type']
            credits = int(session['metadata']['credits'])
            amount_paid = session['amount_total'] / 100
            
            # Update user credits
            db.execute(
                'UPDATE users SET credits = credits + ? WHERE id = ?',
                (credits, user_id)
            )
            
            # Record transaction
            db.execute('''
                INSERT INTO transactions 
                (user_id, type, amount, credits, description, stripe_session_id)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (
                user_id,
                'purchase',
                amount_paid,
                credits,
                f"Purchased {credits} credits via Stripe",
                session['id']
            ))
            
            db.commit()
            
            return {'success': True, 'message': f'Added {credits} credits'}
            
        elif event_type == 'premium_subscription':
            # Premium subscription
            amount_paid = session['amount_total'] / 100
            subscription_id = session.get('subscription')
            
            # Activate premium (30 days from now)
            expires = datetime.now() + timedelta(days=30)
            
            db.execute('''
                UPDATE users 
                SET is_premium = 1, 
                    premium_expires = ?,
                    stripe_customer_id = ?,
                    stripe_subscription_id = ?
                WHERE id = ?
            ''', (
                expires.isoformat(),
                session.get('customer'),
                subscription_id,
                user_id
            ))
            
            # Record transaction
            db.execute('''
                INSERT INTO transactions 
                (user_id, type, amount, credits, description, stripe_session_id)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (
                user_id,
                'subscription',
                amount_paid,
                0,
                'Premium subscription activated',
                session['id']
            ))
            
            db.commit()
            
            return {'success': True, 'message': 'Premium activated'}
    
    @staticmethod
    def handle_subscription_updated(subscription, db):
        """Handle subscription updates (renewal, cancellation)"""
        customer_id = subscription['customer']
        status = subscription['status']
        
        # Find user by customer ID
        user = db.execute(
            'SELECT id FROM users WHERE stripe_customer_id = ?',
            (customer_id,)
        ).fetchone()
        
        if not user:
            return {'error': 'User not found'}
        
        user_id = user['id']
        
        if status == 'active':
            # Subscription renewed
            period_end = datetime.fromtimestamp(subscription['current_period_end'])
            
            db.execute('''
                UPDATE users 
                SET is_premium = 1, premium_expires = ?
                WHERE id = ?
            ''', (period_end.isoformat(), user_id))
            
            db.commit()
            
            return {'success': True, 'message': 'Premium renewed'}
            
        elif status in ['canceled', 'unpaid', 'past_due']:
            # Subscription cancelled or failed
            db.execute(
                'UPDATE users SET is_premium = 0 WHERE id = ?',
                (user_id,)
            )
            
            db.commit()
            
            return {'success': True, 'message': 'Premium deactivated'}
    
    @staticmethod
    def handle_payment_failed(invoice, db):
        """Handle failed payment"""
        customer_id = invoice['customer']
        
        # Find user
        user = db.execute(
            'SELECT id, email FROM users WHERE stripe_customer_id = ?',
            (customer_id,)
        ).fetchone()
        
        if user:
            # TODO: Send email notification about failed payment
            # For now, just log it
            print(f"Payment failed for user {user['email']}")
            
            return {'success': True, 'message': 'Failure recorded'}
        
        return {'error': 'User not found'}


# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def create_stripe_price_if_not_exists():
    """
    Create Stripe Price objects if they don't exist
    Run this once during initial setup
    """
    try:
        # Create product
        product = stripe.Product.create(
            name='Iris-Sync Credits',
            description='Bio-Photonic Credits for Iris-Sync scans'
        )
        
        prices = {}
        
        # Create prices for each package
        for package_type, details in CREDIT_PACKAGES.items():
            price = stripe.Price.create(
                product=product.id,
                unit_amount=int(details['price'] * 100),
                currency='usd',
                metadata={
                    'package_type': package_type,
                    'credits': details['credits']
                }
            )
            prices[package_type] = price.id
        
        # Create premium product
        premium_product = stripe.Product.create(
            name='Iris-Sync Premium',
            description='Unlimited scans, Sync Mode, 90-day history'
        )
        
        # Create premium price
        premium_price = stripe.Price.create(
            product=premium_product.id,
            unit_amount=int(PREMIUM_PRICE * 100),
            currency='usd',
            recurring={'interval': 'month'}
        )
        prices['premium_monthly'] = premium_price.id
        
        return {'success': True, 'prices': prices}
        
    except stripe.error.StripeError as e:
        return {'error': str(e)}


def get_user_payment_methods(stripe_customer_id):
    """Get user's saved payment methods"""
    try:
        payment_methods = stripe.PaymentMethod.list(
            customer=stripe_customer_id,
            type='card'
        )
        
        return {
            'success': True,
            'payment_methods': [
                {
                    'id': pm.id,
                    'brand': pm.card.brand,
                    'last4': pm.card.last4,
                    'exp_month': pm.card.exp_month,
                    'exp_year': pm.card.exp_year
                }
                for pm in payment_methods.data
            ]
        }
    except stripe.error.StripeError as e:
        return {'error': str(e)}


def get_invoice_history(stripe_customer_id, limit=10):
    """Get user's invoice history"""
    try:
        invoices = stripe.Invoice.list(
            customer=stripe_customer_id,
            limit=limit
        )
        
        return {
            'success': True,
            'invoices': [
                {
                    'id': inv.id,
                    'amount': inv.amount_paid / 100,
                    'status': inv.status,
                    'created': datetime.fromtimestamp(inv.created).isoformat(),
                    'invoice_pdf': inv.invoice_pdf
                }
                for inv in invoices.data
            ]
        }
    except stripe.error.StripeError as e:
        return {'error': str(e)}


# ============================================================================
# DATABASE SCHEMA UPDATES
# ============================================================================

def update_database_for_stripe(db):
    """
    Add Stripe-related columns to database
    Run this once to upgrade existing database
    """
    try:
        # Add Stripe columns to users table
        db.executescript('''
            -- Add Stripe customer ID
            ALTER TABLE users ADD COLUMN stripe_customer_id TEXT;
            
            -- Add Stripe subscription ID
            ALTER TABLE users ADD COLUMN stripe_subscription_id TEXT;
            
            -- Add Stripe columns to transactions table
            ALTER TABLE transactions ADD COLUMN stripe_session_id TEXT;
            ALTER TABLE transactions ADD COLUMN stripe_payment_intent_id TEXT;
            ALTER TABLE transactions ADD COLUMN refunded INTEGER DEFAULT 0;
            ALTER TABLE transactions ADD COLUMN refund_amount REAL;
            
            -- Create indexes
            CREATE INDEX IF NOT EXISTS idx_users_stripe_customer 
                ON users(stripe_customer_id);
            CREATE INDEX IF NOT EXISTS idx_transactions_stripe_session 
                ON transactions(stripe_session_id);
        ''')
        
        db.commit()
        return {'success': True}
        
    except Exception as e:
        return {'error': str(e)}


# Export main classes and functions
__all__ = [
    'StripePaymentProcessor',
    'WebhookHandlers',
    'create_stripe_price_if_not_exists',
    'get_user_payment_methods',
    'get_invoice_history',
    'update_database_for_stripe',
    'CREDIT_PACKAGES',
    'PREMIUM_PRICE'
]
