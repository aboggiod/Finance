"""
User Models
"""
from . import db, TimestampMixin
from datetime import datetime
import pytz

class User(db.Model, TimestampMixin):
    """User model for authentication and profile"""
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(255), unique=True, nullable=False, index=True)
    username = db.Column(db.String(80), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)

    # Profile
    first_name = db.Column(db.String(100))
    last_name = db.Column(db.String(100))
    phone = db.Column(db.String(20))

    # 2FA
    two_factor_enabled = db.Column(db.Boolean, default=False)
    two_factor_secret = db.Column(db.String(32))

    # Account status
    is_active = db.Column(db.Boolean, default=True)
    is_verified = db.Column(db.Boolean, default=False)
    email_verified_at = db.Column(db.DateTime)

    # Security
    failed_login_attempts = db.Column(db.Integer, default=0)
    locked_until = db.Column(db.DateTime)
    password_changed_at = db.Column(db.DateTime)

    # Last activity
    last_login_at = db.Column(db.DateTime)
    last_login_ip = db.Column(db.String(45))

    # Relationships
    settings = db.relationship('UserSettings', back_populates='user', uselist=False, cascade='all, delete-orphan')
    bills = db.relationship('Bill', back_populates='user', cascade='all, delete-orphan')
    credit_accounts = db.relationship('CreditAccount', back_populates='user', cascade='all, delete-orphan')
    income = db.relationship('Income', back_populates='user', cascade='all, delete-orphan')
    recurring_income = db.relationship('RecurringIncome', back_populates='user', cascade='all, delete-orphan')
    property_transactions = db.relationship('PropertyTransaction', back_populates='user', cascade='all, delete-orphan')
    goals = db.relationship('Goal', back_populates='user', cascade='all, delete-orphan')
    subscriptions = db.relationship('Subscription', back_populates='user', cascade='all, delete-orphan')
    documents = db.relationship('Document', back_populates='user', cascade='all, delete-orphan')
    plaid_items = db.relationship('PlaidItem', back_populates='user', cascade='all, delete-orphan')
    notifications = db.relationship('Notification', back_populates='user', cascade='all, delete-orphan')
    login_history = db.relationship('LoginHistory', back_populates='user', cascade='all, delete-orphan')

    def __repr__(self):
        return f'<User {self.username}>'

    def to_dict(self):
        """Convert to dictionary"""
        return {
            'id': self.id,
            'email': self.email,
            'username': self.username,
            'first_name': self.first_name,
            'last_name': self.last_name,
            'phone': self.phone,
            'two_factor_enabled': self.two_factor_enabled,
            'is_active': self.is_active,
            'is_verified': self.is_verified,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'last_login_at': self.last_login_at.isoformat() if self.last_login_at else None
        }


class UserSettings(db.Model, TimestampMixin):
    """User financial settings"""
    __tablename__ = 'user_settings'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, unique=True)

    # Financial settings
    monthly_income = db.Column(db.Numeric(10, 2), default=0)
    cushion_amount = db.Column(db.Numeric(10, 2), default=500)
    account_balance = db.Column(db.Numeric(10, 2), default=0)
    balance_last_updated = db.Column(db.DateTime)

    # Checkpoint settings
    checkpoint_mode = db.Column(db.String(20), default='1-10-20')  # 1-10-20, nys-payroll, custom
    checkpoint_count = db.Column(db.Integer, default=3)
    custom_checkpoint_days = db.Column(db.String(100))  # JSON array: [5, 15, 25]
    nys_payroll_start_date = db.Column(db.Date)

    # Preferences
    timezone = db.Column(db.String(50), default='America/New_York')
    currency = db.Column(db.String(3), default='USD')
    date_format = db.Column(db.String(20), default='%m/%d/%Y')
    dark_mode = db.Column(db.Boolean, default=False)

    # Notification preferences
    email_notifications = db.Column(db.Boolean, default=True)
    sms_notifications = db.Column(db.Boolean, default=False)
    push_notifications = db.Column(db.Boolean, default=True)

    # Email notification types
    notify_bill_reminders = db.Column(db.Boolean, default=True)
    notify_low_balance = db.Column(db.Boolean, default=True)
    notify_past_due = db.Column(db.Boolean, default=True)
    notify_weekly_summary = db.Column(db.Boolean, default=True)
    notify_monthly_report = db.Column(db.Boolean, default=True)

    # Relationships
    user = db.relationship('User', back_populates='settings')

    def __repr__(self):
        return f'<UserSettings user_id={self.user_id}>'

    def to_dict(self):
        """Convert to dictionary"""
        return {
            'monthly_income': float(self.monthly_income) if self.monthly_income else 0,
            'cushion_amount': float(self.cushion_amount) if self.cushion_amount else 0,
            'account_balance': float(self.account_balance) if self.account_balance else 0,
            'checkpoint_mode': self.checkpoint_mode,
            'checkpoint_count': self.checkpoint_count,
            'custom_checkpoint_days': self.custom_checkpoint_days,
            'timezone': self.timezone,
            'currency': self.currency,
            'dark_mode': self.dark_mode,
            'email_notifications': self.email_notifications
        }


class LoginHistory(db.Model, TimestampMixin):
    """Login history for security audit"""
    __tablename__ = 'login_history'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)

    # Login details
    login_at = db.Column(db.DateTime, default=lambda: datetime.now(pytz.UTC), nullable=False)
    ip_address = db.Column(db.String(45))
    user_agent = db.Column(db.String(500))
    location = db.Column(db.String(100))

    # Status
    success = db.Column(db.Boolean, default=True)
    failure_reason = db.Column(db.String(255))

    # Relationships
    user = db.relationship('User', back_populates='login_history')

    def __repr__(self):
        return f'<LoginHistory user_id={self.user_id} at {self.login_at}>'
