"""Subscriptions Routes"""
from flask import Blueprint, request, jsonify
from ..utils.decorators import jwt_required_with_user
from ..models import db, Subscription
from ..utils.helpers import parse_date_fields

bp = Blueprint('subscriptions', __name__)

@bp.route('', methods=['GET'])
@jwt_required_with_user
def get_subscriptions(current_user):
    subs = Subscription.query.filter_by(user_id=current_user.id).all()
    return jsonify({'subscriptions': [s.to_dict() for s in subs]}), 200

@bp.route('', methods=['POST'])
@jwt_required_with_user
def create_subscription(current_user):
    data = request.get_json()

    # Parse date fields
    parse_date_fields(data, ['start_date', 'next_billing_date', 'trial_end_date', 'cancellation_date'])

    sub = Subscription(
        user_id=current_user.id,
        name=data.get('name'),
        description=data.get('description'),
        emoji=data.get('emoji', '📺'),
        amount=data.get('amount'),
        billing_cycle=data.get('billing_cycle'),
        start_date=data.get('start_date'),
        next_billing_date=data.get('next_billing_date'),
        trial_end_date=data.get('trial_end_date'),
        cancellation_date=data.get('cancellation_date'),
        is_active=data.get('is_active', True),
        auto_detected=data.get('auto_detected', False),
        plaid_transaction_id=data.get('plaid_transaction_id'),
        notes=data.get('notes')
    )
    db.session.add(sub)
    db.session.commit()
    return jsonify({'subscription': sub.to_dict()}), 201
