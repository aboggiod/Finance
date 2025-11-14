"""
Notification Models
"""
from . import db, TimestampMixin

class Notification(db.Model, TimestampMixin):
    """In-app notifications"""
    __tablename__ = 'notifications'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)

    # Notification details
    title = db.Column(db.String(200), nullable=False)
    message = db.Column(db.Text, nullable=False)
    type = db.Column(db.String(50), default='info')  # info, warning, error, success

    # Status
    read = db.Column(db.Boolean, default=False)
    read_at = db.Column(db.DateTime)

    # Action
    action_url = db.Column(db.String(500))  # URL to navigate to
    action_text = db.Column(db.String(100))  # Button text

    # Related entity
    related_entity_type = db.Column(db.String(50))  # bill, credit, goal, etc.
    related_entity_id = db.Column(db.Integer)

    # Relationships
    user = db.relationship('User', back_populates='notifications')

    def __repr__(self):
        return f'<Notification {self.title}>'

    def to_dict(self):
        """Convert to dictionary"""
        return {
            'id': self.id,
            'title': self.title,
            'message': self.message,
            'type': self.type,
            'read': self.read,
            'read_at': self.read_at.isoformat() if self.read_at else None,
            'action_url': self.action_url,
            'action_text': self.action_text,
            'related_entity_type': self.related_entity_type,
            'related_entity_id': self.related_entity_id,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
