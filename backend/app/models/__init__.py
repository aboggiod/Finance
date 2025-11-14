"""
Database Models Package
"""
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import pytz

db = SQLAlchemy()

class TimestampMixin:
    """Mixin for created_at and updated_at timestamps"""
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(pytz.UTC), nullable=False)
    updated_at = db.Column(db.DateTime, default=lambda: datetime.now(pytz.UTC), onupdate=lambda: datetime.now(pytz.UTC), nullable=False)

# Import all models to make them available
from .user import User, UserSettings, LoginHistory
from .bill import Bill, BillCategory, PastDueInstance
from .credit import CreditAccount
from .income import Income, RecurringIncome
from .property import PropertyTransaction
from .goal import Goal, GoalMilestone
from .subscription import Subscription
from .document import Document
from .plaid import PlaidItem, PlaidAccount, PlaidTransaction
from .notification import Notification

__all__ = [
    'db',
    'TimestampMixin',
    'User',
    'UserSettings',
    'LoginHistory',
    'Bill',
    'BillCategory',
    'PastDueInstance',
    'CreditAccount',
    'Income',
    'RecurringIncome',
    'PropertyTransaction',
    'Goal',
    'GoalMilestone',
    'Subscription',
    'Document',
    'PlaidItem',
    'PlaidAccount',
    'PlaidTransaction',
    'Notification'
]
