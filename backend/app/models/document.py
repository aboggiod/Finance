"""
Document Models
"""
from . import db, TimestampMixin

class Document(db.Model, TimestampMixin):
    """Document storage and receipts"""
    __tablename__ = 'documents'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)

    # Document details
    name = db.Column(db.String(255), nullable=False)
    description = db.Column(db.Text)
    category = db.Column(db.String(100))  # receipt, tax_document, contract, etc.

    # File info
    file_path = db.Column(db.String(500), nullable=False)
    file_name = db.Column(db.String(255), nullable=False)
    file_type = db.Column(db.String(50))  # pdf, png, jpg, etc.
    file_size = db.Column(db.Integer)  # Size in bytes

    # OCR/Extracted data
    extracted_text = db.Column(db.Text)  # OCR text
    extracted_amount = db.Column(db.Numeric(10, 2))  # Extracted amount
    extracted_date = db.Column(db.Date)  # Extracted date
    extracted_merchant = db.Column(db.String(200))  # Extracted merchant name

    # Linked entities
    bill_id = db.Column(db.Integer, db.ForeignKey('bills.id'))
    income_id = db.Column(db.Integer)  # Can link to income
    property_transaction_id = db.Column(db.Integer)  # Can link to property transaction

    # Tags
    tags = db.Column(db.String(500))  # Comma-separated tags

    # Relationships
    user = db.relationship('User', back_populates='documents')

    def __repr__(self):
        return f'<Document {self.name}>'

    def to_dict(self):
        """Convert to dictionary"""
        return {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'category': self.category,
            'file_name': self.file_name,
            'file_type': self.file_type,
            'file_size': self.file_size,
            'extracted_amount': float(self.extracted_amount) if self.extracted_amount else None,
            'extracted_date': self.extracted_date.isoformat() if self.extracted_date else None,
            'extracted_merchant': self.extracted_merchant,
            'bill_id': self.bill_id,
            'tags': self.tags.split(',') if self.tags else [],
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
