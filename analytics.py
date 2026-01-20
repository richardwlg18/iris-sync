"""
Iris-Sync Analytics & Monitoring Module
Tracks metrics, errors, and provides insights
"""

import os
import json
from datetime import datetime, timedelta
from functools import wraps
import time

# Sentry for error tracking
try:
    import sentry_sdk
    from sentry_sdk.integrations.flask import FlaskIntegration
    SENTRY_ENABLED = True
except ImportError:
    SENTRY_ENABLED = False
    print("⚠️  Sentry not installed. Install with: pip install sentry-sdk")


class SentryMonitoring:
    """Sentry error tracking and performance monitoring"""
    
    @staticmethod
    def init_sentry(app):
        """Initialize Sentry with Flask app"""
        if not SENTRY_ENABLED:
            return False
        
        sentry_dsn = os.environ.get('SENTRY_DSN')
        
        if not sentry_dsn:
            print("⚠️  SENTRY_DSN not configured")
            return False
        
        try:
            sentry_sdk.init(
                dsn=sentry_dsn,
                integrations=[FlaskIntegration()],
                
                # Performance monitoring
                traces_sample_rate=1.0,  # 100% of transactions
                
                # Set environment
                environment=os.environ.get('FLASK_ENV', 'development'),
                
                # Release tracking
                release=os.environ.get('APP_VERSION', '1.0.0'),
                
                # Additional options
                attach_stacktrace=True,
                send_default_pii=False,  # Don't send PII
            )
            
            print("✅ Sentry monitoring initialized")
            return True
            
        except Exception as e:
            print(f"❌ Failed to initialize Sentry: {e}")
            return False
    
    @staticmethod
    def capture_exception(exception, context=None):
        """Capture an exception to Sentry"""
        if not SENTRY_ENABLED:
            return
        
        if context:
            sentry_sdk.set_context("custom", context)
        
        sentry_sdk.capture_exception(exception)
    
    @staticmethod
    def capture_message(message, level='info', context=None):
        """Capture a message to Sentry"""
        if not SENTRY_ENABLED:
            return
        
        if context:
            sentry_sdk.set_context("custom", context)
        
        sentry_sdk.capture_message(message, level=level)
    
    @staticmethod
    def set_user(user_id, email=None, username=None):
        """Set current user context for Sentry"""
        if not SENTRY_ENABLED:
            return
        
        sentry_sdk.set_user({
            "id": user_id,
            "email": email,
            "username": username
        })
    
    @staticmethod
    def start_transaction(name, op):
        """Start a performance transaction"""
        if not SENTRY_ENABLED:
            return None
        
        return sentry_sdk.start_transaction(name=name, op=op)


class MetricsCollector:
    """Collect and store application metrics"""
    
    def __init__(self, db_path='iris_sync.db'):
        self.db_path = db_path
        self._ensure_metrics_table()
    
    def _ensure_metrics_table(self):
        """Create metrics table if not exists"""
        import sqlite3
        db = sqlite3.connect(self.db_path)
        db.execute('''
            CREATE TABLE IF NOT EXISTS metrics (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                metric_type TEXT NOT NULL,
                metric_name TEXT NOT NULL,
                value REAL NOT NULL,
                metadata TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        db.execute('''
            CREATE INDEX IF NOT EXISTS idx_metrics_type_name 
            ON metrics(metric_type, metric_name, created_at)
        ''')
        db.commit()
        db.close()
    
    def record_metric(self, metric_type, metric_name, value, metadata=None):
        """Record a metric"""
        import sqlite3
        try:
            db = sqlite3.connect(self.db_path)
            db.execute('''
                INSERT INTO metrics (metric_type, metric_name, value, metadata)
                VALUES (?, ?, ?, ?)
            ''', (
                metric_type,
                metric_name,
                value,
                json.dumps(metadata) if metadata else None
            ))
            db.commit()
            db.close()
        except Exception as e:
            print(f"Failed to record metric: {e}")
    
    def record_scan(self, user_id, duration_ms, quality):
        """Record a scan metric"""
        self.record_metric(
            'scan',
            'completion',
            duration_ms,
            {'user_id': user_id, 'quality': quality}
        )
    
    def record_payment(self, user_id, amount, payment_type):
        """Record a payment metric"""
        self.record_metric(
            'payment',
            payment_type,
            amount,
            {'user_id': user_id}
        )
    
    def record_error(self, error_type, error_message):
        """Record an error metric"""
        self.record_metric(
            'error',
            error_type,
            1,
            {'message': error_message}
        )
    
    def record_api_call(self, endpoint, duration_ms, status_code):
        """Record API call metric"""
        self.record_metric(
            'api',
            endpoint,
            duration_ms,
            {'status_code': status_code}
        )
    
    def get_metrics(self, metric_type, metric_name=None, hours=24):
        """Get metrics for analysis"""
        import sqlite3
        db = sqlite3.connect(self.db_path)
        db.row_factory = sqlite3.Row
        
        since = datetime.now() - timedelta(hours=hours)
        
        if metric_name:
            query = '''
                SELECT * FROM metrics 
                WHERE metric_type = ? AND metric_name = ? 
                AND created_at >= ?
                ORDER BY created_at DESC
            '''
            params = (metric_type, metric_name, since.isoformat())
        else:
            query = '''
                SELECT * FROM metrics 
                WHERE metric_type = ? 
                AND created_at >= ?
                ORDER BY created_at DESC
            '''
            params = (metric_type, since.isoformat())
        
        results = db.execute(query, params).fetchall()
        db.close()
        
        return [dict(row) for row in results]


class AnalyticsEngine:
    """Advanced analytics and insights"""
    
    def __init__(self, db_path='iris_sync.db'):
        self.db_path = db_path
    
    def get_user_stats(self):
        """Get overall user statistics"""
        import sqlite3
        db = sqlite3.connect(self.db_path)
        db.row_factory = sqlite3.Row
        
        stats = {}
        
        # Total users
        stats['total_users'] = db.execute(
            'SELECT COUNT(*) as count FROM users'
        ).fetchone()['count']
        
        # Active users (scanned in last 7 days)
        since = datetime.now() - timedelta(days=7)
        stats['active_users_7d'] = db.execute('''
            SELECT COUNT(DISTINCT user_id) as count FROM scans 
            WHERE created_at >= ?
        ''', (since.isoformat(),)).fetchone()['count']
        
        # Premium users
        stats['premium_users'] = db.execute(
            'SELECT COUNT(*) as count FROM users WHERE is_premium = 1'
        ).fetchone()['count']
        
        # New users today
        today = datetime.now().date().isoformat()
        stats['new_users_today'] = db.execute('''
            SELECT COUNT(*) as count FROM users 
            WHERE DATE(created_at) = DATE(?)
        ''', (today,)).fetchone()['count']
        
        db.close()
        return stats
    
    def get_revenue_stats(self):
        """Get revenue statistics"""
        import sqlite3
        db = sqlite3.connect(self.db_path)
        db.row_factory = sqlite3.Row
        
        stats = {}
        
        # Total revenue
        total = db.execute('''
            SELECT SUM(amount) as total FROM transactions 
            WHERE refunded = 0
        ''').fetchone()
        stats['total_revenue'] = total['total'] or 0
        
        # Revenue today
        today = datetime.now().date().isoformat()
        today_rev = db.execute('''
            SELECT SUM(amount) as total FROM transactions 
            WHERE refunded = 0 AND DATE(created_at) = DATE(?)
        ''', (today,)).fetchone()
        stats['revenue_today'] = today_rev['total'] or 0
        
        # Revenue this month
        month_start = datetime.now().replace(day=1).isoformat()
        month_rev = db.execute('''
            SELECT SUM(amount) as total FROM transactions 
            WHERE refunded = 0 AND created_at >= ?
        ''', (month_start,)).fetchone()
        stats['revenue_month'] = month_rev['total'] or 0
        
        # MRR (Monthly Recurring Revenue from subscriptions)
        mrr = db.execute('''
            SELECT COUNT(*) * 9.99 as mrr FROM users 
            WHERE is_premium = 1
        ''').fetchone()
        stats['mrr'] = mrr['mrr'] or 0
        
        # Average transaction value
        avg = db.execute('''
            SELECT AVG(amount) as avg FROM transactions 
            WHERE refunded = 0 AND amount > 0
        ''').fetchone()
        stats['avg_transaction'] = avg['avg'] or 0
        
        db.close()
        return stats
    
    def get_scan_stats(self):
        """Get scan statistics"""
        import sqlite3
        db = sqlite3.connect(self.db_path)
        db.row_factory = sqlite3.Row
        
        stats = {}
        
        # Total scans
        stats['total_scans'] = db.execute(
            'SELECT COUNT(*) as count FROM scans'
        ).fetchone()['count']
        
        # Scans today
        today = datetime.now().date().isoformat()
        stats['scans_today'] = db.execute('''
            SELECT COUNT(*) as count FROM scans 
            WHERE DATE(created_at) = DATE(?)
        ''', (today,)).fetchone()['count']
        
        # Average energy level
        avg = db.execute(
            'SELECT AVG(energy_level) as avg FROM scans'
        ).fetchone()
        stats['avg_energy'] = round(avg['avg'], 1) if avg['avg'] else 0
        
        # Average sexual power
        avg = db.execute(
            'SELECT AVG(sexual_power) as avg FROM scans'
        ).fetchone()
        stats['avg_power'] = round(avg['avg'], 1) if avg['avg'] else 0
        
        # Quality distribution
        quality_dist = db.execute('''
            SELECT image_quality, COUNT(*) as count 
            FROM scans 
            GROUP BY image_quality
        ''').fetchall()
        stats['quality_distribution'] = {
            row['image_quality']: row['count'] 
            for row in quality_dist
        }
        
        db.close()
        return stats
    
    def get_time_series_data(self, metric, days=30):
        """Get time series data for charts"""
        import sqlite3
        db = sqlite3.connect(self.db_path)
        db.row_factory = sqlite3.Row
        
        start_date = datetime.now() - timedelta(days=days)
        
        if metric == 'users':
            # Daily new users
            data = db.execute('''
                SELECT DATE(created_at) as date, COUNT(*) as value
                FROM users
                WHERE created_at >= ?
                GROUP BY DATE(created_at)
                ORDER BY date
            ''', (start_date.isoformat(),)).fetchall()
            
        elif metric == 'scans':
            # Daily scans
            data = db.execute('''
                SELECT DATE(created_at) as date, COUNT(*) as value
                FROM scans
                WHERE created_at >= ?
                GROUP BY DATE(created_at)
                ORDER BY date
            ''', (start_date.isoformat(),)).fetchall()
            
        elif metric == 'revenue':
            # Daily revenue
            data = db.execute('''
                SELECT DATE(created_at) as date, SUM(amount) as value
                FROM transactions
                WHERE created_at >= ? AND refunded = 0
                GROUP BY DATE(created_at)
                ORDER BY date
            ''', (start_date.isoformat(),)).fetchall()
        
        else:
            db.close()
            return []
        
        db.close()
        return [{'date': row['date'], 'value': row['value']} for row in data]
    
    def get_cohort_analysis(self):
        """Get cohort retention analysis"""
        import sqlite3
        db = sqlite3.connect(self.db_path)
        db.row_factory = sqlite3.Row
        
        # Users by registration month who are still active
        cohorts = db.execute('''
            WITH user_cohorts AS (
                SELECT 
                    id,
                    strftime('%Y-%m', created_at) as cohort_month,
                    created_at
                FROM users
            ),
            user_activity AS (
                SELECT 
                    user_id,
                    MAX(created_at) as last_scan
                FROM scans
                GROUP BY user_id
            )
            SELECT 
                uc.cohort_month,
                COUNT(DISTINCT uc.id) as total_users,
                COUNT(DISTINCT CASE 
                    WHEN ua.last_scan >= datetime('now', '-30 days') 
                    THEN uc.id 
                END) as active_users
            FROM user_cohorts uc
            LEFT JOIN user_activity ua ON uc.id = ua.user_id
            GROUP BY uc.cohort_month
            ORDER BY uc.cohort_month DESC
            LIMIT 12
        ''').fetchall()
        
        db.close()
        
        return [
            {
                'month': row['cohort_month'],
                'total': row['total_users'],
                'active': row['active_users'],
                'retention': round(row['active_users'] / row['total_users'] * 100, 1) if row['total_users'] > 0 else 0
            }
            for row in cohorts
        ]


def performance_monitor(func):
    """Decorator to monitor function performance"""
    @wraps(func)
    def wrapper(*args, **kwargs):
        start_time = time.time()
        
        try:
            result = func(*args, **kwargs)
            duration = (time.time() - start_time) * 1000  # ms
            
            # Record metric
            collector = MetricsCollector()
            collector.record_api_call(
                func.__name__,
                duration,
                200
            )
            
            # Send to Sentry if slow
            if duration > 1000:  # > 1 second
                SentryMonitoring.capture_message(
                    f"Slow function: {func.__name__} took {duration:.0f}ms",
                    level='warning',
                    context={'duration_ms': duration}
                )
            
            return result
            
        except Exception as e:
            duration = (time.time() - start_time) * 1000
            
            # Record error metric
            collector = MetricsCollector()
            collector.record_api_call(
                func.__name__,
                duration,
                500
            )
            
            # Capture exception
            SentryMonitoring.capture_exception(
                e,
                context={
                    'function': func.__name__,
                    'duration_ms': duration
                }
            )
            
            raise
    
    return wrapper


class RealTimeMetrics:
    """Real-time metrics tracking in memory"""
    
    def __init__(self):
        self.counters = {}
        self.gauges = {}
        self.timers = {}
    
    def increment(self, metric_name, value=1):
        """Increment a counter"""
        if metric_name not in self.counters:
            self.counters[metric_name] = 0
        self.counters[metric_name] += value
    
    def set_gauge(self, metric_name, value):
        """Set a gauge value"""
        self.gauges[metric_name] = value
    
    def record_time(self, metric_name, duration_ms):
        """Record timing"""
        if metric_name not in self.timers:
            self.timers[metric_name] = []
        self.timers[metric_name].append(duration_ms)
        
        # Keep only last 100 values
        if len(self.timers[metric_name]) > 100:
            self.timers[metric_name] = self.timers[metric_name][-100:]
    
    def get_all_metrics(self):
        """Get all current metrics"""
        return {
            'counters': self.counters,
            'gauges': self.gauges,
            'timers': {
                name: {
                    'count': len(times),
                    'avg': sum(times) / len(times) if times else 0,
                    'min': min(times) if times else 0,
                    'max': max(times) if times else 0
                }
                for name, times in self.timers.items()
            }
        }
    
    def reset(self):
        """Reset all metrics"""
        self.counters = {}
        self.gauges = {}
        self.timers = {}


# Global instance
realtime_metrics = RealTimeMetrics()


# Export
__all__ = [
    'SentryMonitoring',
    'MetricsCollector',
    'AnalyticsEngine',
    'performance_monitor',
    'RealTimeMetrics',
    'realtime_metrics'
]
