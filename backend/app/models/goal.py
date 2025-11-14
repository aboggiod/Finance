"""
Goal Models
"""
from . import db, TimestampMixin

class Goal(db.Model, TimestampMixin):
    """Financial goals"""
    __tablename__ = 'goals'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)

    # Goal details
    name = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    emoji = db.Column(db.String(10), default='🎯')

    # Financial target
    target_amount = db.Column(db.Numeric(10, 2), nullable=False)
    current_amount = db.Column(db.Numeric(10, 2), default=0)

    # Timeline
    target_date = db.Column(db.Date)
    started_at = db.Column(db.Date)

    # Status
    status = db.Column(db.String(20), default='active')  # active, completed, abandoned
    priority = db.Column(db.Integer, default=5)  # 1-10

    # Relationships
    user = db.relationship('User', back_populates='goals')
    milestones = db.relationship('GoalMilestone', back_populates='goal', cascade='all, delete-orphan')

    def __repr__(self):
        return f'<Goal {self.name}>'

    @property
    def progress_percentage(self):
        """Calculate progress percentage"""
        if self.target_amount > 0:
            return round((float(self.current_amount) / float(self.target_amount)) * 100, 1)
        return 0

    def to_dict(self):
        """Convert to dictionary"""
        return {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'emoji': self.emoji,
            'target_amount': float(self.target_amount),
            'current_amount': float(self.current_amount),
            'progress_percentage': self.progress_percentage,
            'target_date': self.target_date.isoformat() if self.target_date else None,
            'started_at': self.started_at.isoformat() if self.started_at else None,
            'status': self.status,
            'priority': self.priority,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }


class GoalMilestone(db.Model, TimestampMixin):
    """Goal milestones for tracking progress"""
    __tablename__ = 'goal_milestones'

    id = db.Column(db.Integer, primary_key=True)
    goal_id = db.Column(db.Integer, db.ForeignKey('goals.id'), nullable=False)

    # Milestone details
    name = db.Column(db.String(200), nullable=False)
    amount = db.Column(db.Numeric(10, 2), nullable=False)
    achieved_at = db.Column(db.DateTime)
    notes = db.Column(db.Text)

    # Relationships
    goal = db.relationship('Goal', back_populates='milestones')

    def __repr__(self):
        return f'<GoalMilestone {self.name}>'

    def to_dict(self):
        """Convert to dictionary"""
        return {
            'id': self.id,
            'goal_id': self.goal_id,
            'name': self.name,
            'amount': float(self.amount),
            'achieved_at': self.achieved_at.isoformat() if self.achieved_at else None,
            'notes': self.notes
        }
