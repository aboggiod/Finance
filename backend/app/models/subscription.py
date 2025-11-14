"""
Subscription Models
"""
from . import db, TimestampMixin

class Subscription(db.Model, TimestampMixin):
    """Subscription tracking"""
    __tablename__ = 'subscriptions'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)

    # Subscription details
    name = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    emoji = db.Column(db.String(10), default='📺')

    # Pricing
    amount = db.Column(db.Numeric(10, 2), nullable=False)
    billing_cycle = db.Column(db.String(20), nullable=False)  # monthly, annual, quarterly

    # Dates
    start_date = db.Column(db.Date, nullable=False)
    next_billing_date = db.Column(db.Date)
    trial_end_date = db.Column(db.Date)  # Free trial end
    cancellation_date = db.Column(db.Date)

    # Status
    status = db.Column(db.String(20), default='active')  # active, cancelled, trial
    auto_renew = db.Column(db.Boolean, default=True)

    # Additional info
    category = db.Column(db.String(100))  # streaming, software, news, etc.
    website = db.Column(db.String(500))
    notes = db.Column(db.Text)

    # Detection
    auto_detected = db.Column(db.Boolean, default=False)  # Was this auto-detected from transactions?
    plaid_transaction_id = db.Column(db.String(255))

    # Relationships
    user = db.relationship('User', back_populates='subscriptions')

    def __repr__(self):
        return f'<Subscription {self.name}>'

    @property
    def annual_cost(self):
        """Calculate annual cost"""
        amount = float(self.amount)
        if self.billing_cycle == 'monthly':
            return amount * 12
        elif self.billing_cycle == 'quarterly':
            return amount * 4
        elif self.billing_cycle == 'annual':
            return amount
        return 0

    def to_dict(self):
        """Convert to dictionary"""
        return {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'emoji': self.emoji,
            'amount': float(self.amount),
            'billing_cycle': self.billing_cycle,
            'annual_cost': self.annual_cost,
            'start_date': self.start_date.isoformat() if self.start_date else None,
            'next_billing_date': self.next_billing_date.isoformat() if self.next_billing_date else None,
            'trial_end_date': self.trial_end_date.isoformat() if self.trial_end_date else None,
            'status': self.status,
            'auto_renew': self.auto_renew,
            'category': self.category,
            'website': self.website,
            'notes': self.notes,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
