"""
Credit Account Models
"""
from . import db, TimestampMixin

class CreditAccount(db.Model, TimestampMixin):
    """Credit cards and loans"""
    __tablename__ = 'credit_accounts'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)

    # Account details
    name = db.Column(db.String(200), nullable=False)
    emoji = db.Column(db.String(10), default='💳')
    account_type = db.Column(db.String(20), nullable=False)  # credit_card, loan

    # Balance information
    current_balance = db.Column(db.Numeric(10, 2), nullable=False, default=0)
    credit_limit = db.Column(db.Numeric(10, 2))  # NULL for loans
    minimum_payment = db.Column(db.Numeric(10, 2), nullable=False, default=0)

    # Interest
    apr = db.Column(db.Numeric(5, 2))  # Annual Percentage Rate

    # Payment dates
    cycle_close_day = db.Column(db.Integer)  # Day of month (1-31)
    payment_due_day = db.Column(db.Integer)  # Day of month (1-31)

    # Status
    is_active = db.Column(db.Boolean, default=True)
    notes = db.Column(db.Text)

    # Plaid integration
    plaid_account_id = db.Column(db.String(255))  # Link to Plaid account

    # Relationships
    user = db.relationship('User', back_populates='credit_accounts')
    past_due_instances = db.relationship('PastDueInstance', back_populates='credit_account', cascade='all, delete-orphan')

    def __repr__(self):
        return f'<CreditAccount {self.name}>'

    @property
    def utilization(self):
        """Calculate credit utilization percentage"""
        if self.account_type == 'credit_card' and self.credit_limit and self.credit_limit > 0:
            return round((float(self.current_balance) / float(self.credit_limit)) * 100, 1)
        return 0

    def to_dict(self):
        """Convert to dictionary"""
        return {
            'id': self.id,
            'name': self.name,
            'emoji': self.emoji,
            'account_type': self.account_type,
            'current_balance': float(self.current_balance),
            'credit_limit': float(self.credit_limit) if self.credit_limit else None,
            'minimum_payment': float(self.minimum_payment),
            'apr': float(self.apr) if self.apr else None,
            'cycle_close_day': self.cycle_close_day,
            'payment_due_day': self.payment_due_day,
            'utilization': self.utilization,
            'is_active': self.is_active,
            'notes': self.notes,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
