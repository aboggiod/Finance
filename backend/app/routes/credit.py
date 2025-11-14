"""
Credit Account Routes
"""
from flask import Blueprint, request, jsonify
from ..utils.decorators import jwt_required_with_user
from ..models import db, CreditAccount

bp = Blueprint('credit', __name__)


@bp.route('', methods=['GET'])
@jwt_required_with_user
def get_credit_accounts(current_user):
    """Get all credit accounts"""
    accounts = CreditAccount.query.filter_by(user_id=current_user.id).all()
    return jsonify({'accounts': [a.to_dict() for a in accounts]}), 200


@bp.route('/<int:account_id>', methods=['GET'])
@jwt_required_with_user
def get_credit_account(current_user, account_id):
    """Get single credit account"""
    account = CreditAccount.query.filter_by(id=account_id, user_id=current_user.id).first()
    if not account:
        return jsonify({'error': 'Account not found'}), 404
    return jsonify({'account': account.to_dict()}), 200


@bp.route('', methods=['POST'])
@jwt_required_with_user
def create_credit_account(current_user):
    """Create new credit account"""
    data = request.get_json()

    account = CreditAccount(
        user_id=current_user.id,
        name=data.get('name'),
        account_type=data.get('account_type'),
        current_balance=data.get('current_balance', 0),
        credit_limit=data.get('credit_limit'),
        minimum_payment=data.get('minimum_payment', 0),
        apr=data.get('apr'),
        cycle_close_day=data.get('cycle_close_day'),
        payment_due_day=data.get('payment_due_day'),
        notes=data.get('notes')
    )

    db.session.add(account)
    db.session.commit()

    return jsonify({'message': 'Account created', 'account': account.to_dict()}), 201


@bp.route('/<int:account_id>', methods=['PUT'])
@jwt_required_with_user
def update_credit_account(current_user, account_id):
    """Update credit account"""
    account = CreditAccount.query.filter_by(id=account_id, user_id=current_user.id).first()
    if not account:
        return jsonify({'error': 'Account not found'}), 404

    data = request.get_json()

    if 'name' in data:
        account.name = data['name']
    if 'emoji' in data:
        account.emoji = data['emoji']
    if 'current_balance' in data:
        account.current_balance = data['current_balance']
    if 'credit_limit' in data:
        account.credit_limit = data['credit_limit']
    if 'minimum_payment' in data:
        account.minimum_payment = data['minimum_payment']
    if 'apr' in data:
        account.apr = data['apr']
    if 'notes' in data:
        account.notes = data['notes']

    db.session.commit()

    return jsonify({'message': 'Account updated', 'account': account.to_dict()}), 200


@bp.route('/<int:account_id>', methods=['DELETE'])
@jwt_required_with_user
def delete_credit_account(current_user, account_id):
    """Delete credit account"""
    account = CreditAccount.query.filter_by(id=account_id, user_id=current_user.id).first()
    if not account:
        return jsonify({'error': 'Account not found'}), 404

    db.session.delete(account)
    db.session.commit()

    return jsonify({'message': 'Account deleted'}), 200
