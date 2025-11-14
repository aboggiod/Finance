"""
Plaid Integration Models
"""
from . import db, TimestampMixin

class PlaidItem(db.Model, TimestampMixin):
    """Plaid linked items (bank connections)"""
    __tablename__ = 'plaid_items'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)

    # Plaid identifiers
    item_id = db.Column(db.String(255), unique=True, nullable=False)
    access_token = db.Column(db.String(255), nullable=False)

    # Institution info
    institution_id = db.Column(db.String(255))
    institution_name = db.Column(db.String(200))

    # Status
    status = db.Column(db.String(20), default='active')  # active, error, relink_required
    last_successful_update = db.Column(db.DateTime)
    error = db.Column(db.Text)

    # Webhooks
    webhook_url = db.Column(db.String(500))

    # Relationships
    user = db.relationship('User', back_populates='plaid_items')
    accounts = db.relationship('PlaidAccount', back_populates='item', cascade='all, delete-orphan')

    def __repr__(self):
        return f'<PlaidItem {self.institution_name}>'

    def to_dict(self):
        """Convert to dictionary"""
        return {
            'id': self.id,
            'item_id': self.item_id,
            'institution_id': self.institution_id,
            'institution_name': self.institution_name,
            'status': self.status,
            'last_successful_update': self.last_successful_update.isoformat() if self.last_successful_update else None,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }


class PlaidAccount(db.Model, TimestampMixin):
    """Plaid bank accounts"""
    __tablename__ = 'plaid_accounts'

    id = db.Column(db.Integer, primary_key=True)
    item_id = db.Column(db.Integer, db.ForeignKey('plaid_items.id'), nullable=False)

    # Plaid identifiers
    account_id = db.Column(db.String(255), unique=True, nullable=False)

    # Account info
    name = db.Column(db.String(200))
    official_name = db.Column(db.String(200))
    type = db.Column(db.String(50))  # checking, savings, credit card, etc.
    subtype = db.Column(db.String(50))

    # Balance
    current_balance = db.Column(db.Numeric(12, 2))
    available_balance = db.Column(db.Numeric(12, 2))
    limit = db.Column(db.Numeric(12, 2))  # Credit limit for credit accounts
    currency = db.Column(db.String(3), default='USD')

    # Mask (last 4 digits)
    mask = db.Column(db.String(10))

    # Link to credit account
    linked_credit_account_id = db.Column(db.Integer, db.ForeignKey('credit_accounts.id'))

    # Relationships
    item = db.relationship('PlaidItem', back_populates='accounts')
    transactions = db.relationship('PlaidTransaction', back_populates='account', cascade='all, delete-orphan')

    def __repr__(self):
        return f'<PlaidAccount {self.name}>'

    def to_dict(self):
        """Convert to dictionary"""
        return {
            'id': self.id,
            'account_id': self.account_id,
            'name': self.name,
            'official_name': self.official_name,
            'type': self.type,
            'subtype': self.subtype,
            'current_balance': float(self.current_balance) if self.current_balance else None,
            'available_balance': float(self.available_balance) if self.available_balance else None,
            'mask': self.mask,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }


class PlaidTransaction(db.Model, TimestampMixin):
    """Plaid transactions"""
    __tablename__ = 'plaid_transactions'

    id = db.Column(db.Integer, primary_key=True)
    account_id = db.Column(db.Integer, db.ForeignKey('plaid_accounts.id'), nullable=False)

    # Plaid identifier
    transaction_id = db.Column(db.String(255), unique=True, nullable=False)

    # Transaction details
    name = db.Column(db.String(500))
    merchant_name = db.Column(db.String(200))
    amount = db.Column(db.Numeric(10, 2), nullable=False)
    iso_currency_code = db.Column(db.String(3), default='USD')

    # Dates
    date = db.Column(db.Date, nullable=False)
    authorized_date = db.Column(db.Date)

    # Categories
    category = db.Column(db.String(500))  # JSON array from Plaid
    personal_finance_category = db.Column(db.String(100))

    # Status
    pending = db.Column(db.Boolean, default=False)

    # Location
    location = db.Column(db.String(500))  # JSON data

    # Linked entities
    bill_id = db.Column(db.Integer, db.ForeignKey('bills.id'))
    subscription_id = db.Column(db.Integer, db.ForeignKey('subscriptions.id'))

    # Categorization
    user_category = db.Column(db.String(100))  # User override category
    hidden = db.Column(db.Boolean, default=False)  # Hide from reports

    # Relationships
    account = db.relationship('PlaidAccount', back_populates='transactions')

    def __repr__(self):
        return f'<PlaidTransaction {self.name} ${self.amount}>'

    def to_dict(self):
        """Convert to dictionary"""
        return {
            'id': self.id,
            'transaction_id': self.transaction_id,
            'name': self.name,
            'merchant_name': self.merchant_name,
            'amount': float(self.amount),
            'date': self.date.isoformat() if self.date else None,
            'category': self.category,
            'personal_finance_category': self.personal_finance_category,
            'pending': self.pending,
            'bill_id': self.bill_id,
            'subscription_id': self.subscription_id,
            'user_category': self.user_category,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
