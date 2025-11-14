"""
Property Transaction Models
"""
from . import db, TimestampMixin

class PropertyTransaction(db.Model, TimestampMixin):
    """Investment property income and expenses"""
    __tablename__ = 'property_transactions'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)

    # Transaction details
    transaction_type = db.Column(db.String(20), nullable=False)  # income, expense
    description = db.Column(db.String(500), nullable=False)
    amount = db.Column(db.Numeric(10, 2), nullable=False)
    date = db.Column(db.Date, nullable=False)

    # Categorization
    category = db.Column(db.String(100))  # rent, maintenance, utilities, etc.
    property_name = db.Column(db.String(200))  # If managing multiple properties

    # Additional info
    notes = db.Column(db.Text)

    # Relationships
    user = db.relationship('User', back_populates='property_transactions')

    def __repr__(self):
        return f'<PropertyTransaction {self.transaction_type} ${self.amount}>'

    def to_dict(self):
        """Convert to dictionary"""
        return {
            'id': self.id,
            'transaction_type': self.transaction_type,
            'description': self.description,
            'amount': float(self.amount),
            'date': self.date.isoformat() if self.date else None,
            'category': self.category,
            'property_name': self.property_name,
            'notes': self.notes,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
