"""
Income Models
"""
from . import db, TimestampMixin

class Income(db.Model, TimestampMixin):
    """One-time or expected income"""
    __tablename__ = 'income'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)

    # Income details
    source = db.Column(db.String(200), nullable=False)
    amount = db.Column(db.Numeric(10, 2), nullable=False)

    # Dates
    date_expected = db.Column(db.Date)
    date_received = db.Column(db.Date)

    # Status
    status = db.Column(db.String(20), default='expected')  # expected, received
    notes = db.Column(db.Text)

    # Plaid integration
    plaid_transaction_id = db.Column(db.String(255))

    # Relationships
    user = db.relationship('User', back_populates='income')

    def __repr__(self):
        return f'<Income {self.source} ${self.amount}>'

    def to_dict(self):
        """Convert to dictionary"""
        return {
            'id': self.id,
            'source': self.source,
            'amount': float(self.amount),
            'date_expected': self.date_expected.isoformat() if self.date_expected else None,
            'date_received': self.date_received.isoformat() if self.date_received else None,
            'status': self.status,
            'notes': self.notes,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }


class RecurringIncome(db.Model, TimestampMixin):
    """Recurring income sources (paychecks, etc.)"""
    __tablename__ = 'recurring_income'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)

    # Income details
    source = db.Column(db.String(200), nullable=False)
    amount = db.Column(db.Numeric(10, 2), nullable=False)

    # Recurrence
    frequency = db.Column(db.String(20), nullable=False)  # weekly, bi-weekly, monthly
    start_date = db.Column(db.Date, nullable=False)
    end_date = db.Column(db.Date)  # NULL if ongoing
    day_of_month = db.Column(db.Integer)  # For monthly income

    # Status
    active = db.Column(db.Boolean, default=True)
    notes = db.Column(db.Text)

    # Relationships
    user = db.relationship('User', back_populates='recurring_income')

    def __repr__(self):
        return f'<RecurringIncome {self.source} {self.frequency}>'

    def to_dict(self):
        """Convert to dictionary"""
        return {
            'id': self.id,
            'source': self.source,
            'amount': float(self.amount),
            'frequency': self.frequency,
            'start_date': self.start_date.isoformat() if self.start_date else None,
            'end_date': self.end_date.isoformat() if self.end_date else None,
            'day_of_month': self.day_of_month,
            'active': self.active,
            'notes': self.notes,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
