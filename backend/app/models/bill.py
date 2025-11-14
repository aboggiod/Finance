"""
Bill Models
"""
from . import db, TimestampMixin

class BillCategory(db.Model):
    """Bill categories"""
    __tablename__ = 'bill_categories'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False)
    emoji = db.Column(db.String(10), default='📄')
    sort_order = db.Column(db.Integer, default=999)

    # Relationships
    bills = db.relationship('Bill', back_populates='category_obj')

    def __repr__(self):
        return f'<BillCategory {self.name}>'


class Bill(db.Model, TimestampMixin):
    """Bills and recurring expenses"""
    __tablename__ = 'bills'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)

    # Bill details
    name = db.Column(db.String(200), nullable=False)
    emoji = db.Column(db.String(10), default='📄')
    category = db.Column(db.String(100), db.ForeignKey('bill_categories.name'))
    amount = db.Column(db.Numeric(10, 2), nullable=False)

    # Due date information
    due_day = db.Column(db.Integer)  # Day of month (1-31) for monthly bills
    due_date = db.Column(db.Date)  # Specific date for one-time bills
    frequency = db.Column(db.String(20), default='monthly')  # monthly, one-time, bi-monthly, annual

    # Status
    status = db.Column(db.String(20), default='pending')  # pending, paid, overdue
    autopay = db.Column(db.Boolean, default=False)
    last_paid_date = db.Column(db.Date)

    # Notes
    notes = db.Column(db.Text)

    # Relationships
    user = db.relationship('User', back_populates='bills')
    category_obj = db.relationship('BillCategory', back_populates='bills')
    past_due_instances = db.relationship('PastDueInstance', back_populates='bill', cascade='all, delete-orphan')

    def __repr__(self):
        return f'<Bill {self.name}>'

    def to_dict(self):
        """Convert to dictionary"""
        return {
            'id': self.id,
            'name': self.name,
            'emoji': self.emoji,
            'category': self.category,
            'amount': float(self.amount),
            'due_day': self.due_day,
            'due_date': self.due_date.isoformat() if self.due_date else None,
            'frequency': self.frequency,
            'status': self.status,
            'autopay': self.autopay,
            'last_paid_date': self.last_paid_date.isoformat() if self.last_paid_date else None,
            'notes': self.notes,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }


class PastDueInstance(db.Model, TimestampMixin):
    """Past due bill instances"""
    __tablename__ = 'past_due_instances'

    id = db.Column(db.Integer, primary_key=True)

    # Can be linked to either bill or credit account
    bill_id = db.Column(db.Integer, db.ForeignKey('bills.id'))
    credit_account_id = db.Column(db.Integer, db.ForeignKey('credit_accounts.id'))

    # Past due details
    period = db.Column(db.String(50), nullable=False)  # e.g., "November 2025"
    amount = db.Column(db.Numeric(10, 2), nullable=False)

    # Relationships
    bill = db.relationship('Bill', back_populates='past_due_instances')
    credit_account = db.relationship('CreditAccount', back_populates='past_due_instances')

    def __repr__(self):
        return f'<PastDueInstance {self.period} ${self.amount}>'

    def to_dict(self):
        """Convert to dictionary"""
        return {
            'id': self.id,
            'bill_id': self.bill_id,
            'credit_account_id': self.credit_account_id,
            'period': self.period,
            'amount': float(self.amount),
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
