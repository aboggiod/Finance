"""Goals Routes"""
from datetime import datetime
from flask import Blueprint, request, jsonify
from ..utils.decorators import jwt_required_with_user
from ..models import db, Goal
from ..utils.helpers import parse_date_fields

bp = Blueprint('goals', __name__)

@bp.route('', methods=['GET'])
@jwt_required_with_user
def get_goals(current_user):
    goals = Goal.query.filter_by(user_id=current_user.id).all()
    return jsonify({'goals': [g.to_dict() for g in goals]}), 200

@bp.route('', methods=['POST'])
@jwt_required_with_user
def create_goal(current_user):
    data = request.get_json()

    # Parse date fields
    parse_date_fields(data, ['target_date', 'started_at'])

    goal = Goal(
        user_id=current_user.id,
        name=data.get('name'),
        description=data.get('description'),
        emoji=data.get('emoji'),
        target_amount=data.get('target_amount'),
        current_amount=data.get('current_amount', 0),
        target_date=data.get('target_date'),
        started_at=data.get('started_at'),
        status=data.get('status', 'in_progress'),
        priority=data.get('priority')
    )
    db.session.add(goal)
    db.session.commit()
    return jsonify({'goal': goal.to_dict()}), 201

@bp.route('/<int:goal_id>', methods=['PUT'])
@jwt_required_with_user
def update_goal(current_user, goal_id):
    goal = Goal.query.filter_by(id=goal_id, user_id=current_user.id).first()
    if not goal:
        return jsonify({'error': 'Goal not found'}), 404

    data = request.get_json()

    # Parse date fields
    parse_date_fields(data, ['target_date', 'started_at'])

    for key, value in data.items():
        if hasattr(goal, key):
            setattr(goal, key, value)

    db.session.commit()
    return jsonify({'goal': goal.to_dict()}), 200
