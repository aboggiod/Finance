"""
Plaid Integration Routes
"""
from flask import Blueprint, request, jsonify, current_app
from ..utils.decorators import jwt_required_with_user
from ..services.plaid_service import PlaidService
from ..models import PlaidItem

bp = Blueprint('plaid', __name__)


@bp.route('/create-link-token', methods=['POST'])
@jwt_required_with_user
def create_link_token(current_user):
    """Create Plaid Link token"""
    plaid_service = PlaidService()

    token_data, status = plaid_service.create_link_token(
        current_user.id,
        current_user.email
    )

    return jsonify(token_data), status


@bp.route('/exchange-token', methods=['POST'])
@jwt_required_with_user
def exchange_public_token(current_user):
    """Exchange public token for access token"""
    data = request.get_json()

    public_token = data.get('public_token')
    institution_id = data.get('institution_id')
    institution_name = data.get('institution_name')

    if not public_token:
        return jsonify({'error': 'Public token is required'}), 400

    plaid_service = PlaidService()

    plaid_item, error = plaid_service.exchange_public_token(
        current_user.id,
        public_token,
        institution_id,
        institution_name
    )

    if error:
        return jsonify({'error': error}), 400

    return jsonify({
        'message': 'Bank linked successfully',
        'item': plaid_item.to_dict()
    }), 201


@bp.route('/items', methods=['GET'])
@jwt_required_with_user
def get_plaid_items(current_user):
    """Get all Plaid items for user"""
    items = PlaidItem.query.filter_by(user_id=current_user.id).all()
    return jsonify({'items': [i.to_dict() for i in items]}), 200


@bp.route('/items/<int:item_id>/sync', methods=['POST'])
@jwt_required_with_user
def sync_item(current_user, item_id):
    """Sync accounts and transactions for an item"""
    item = PlaidItem.query.filter_by(id=item_id, user_id=current_user.id).first()
    if not item:
        return jsonify({'error': 'Item not found'}), 404

    plaid_service = PlaidService()

    # Sync accounts
    accounts, error = plaid_service.sync_accounts(item_id)
    if error:
        return jsonify({'error': error}), 400

    # Sync transactions
    added, modified, removed, error = plaid_service.sync_transactions(item_id)
    if error:
        return jsonify({'error': error}), 400

    return jsonify({
        'message': 'Sync completed',
        'accounts_synced': len(accounts),
        'transactions_added': added,
        'transactions_modified': modified,
        'transactions_removed': removed
    }), 200


@bp.route('/items/<int:item_id>', methods=['DELETE'])
@jwt_required_with_user
def remove_item(current_user, item_id):
    """Remove Plaid item (unlink bank)"""
    item = PlaidItem.query.filter_by(id=item_id, user_id=current_user.id).first()
    if not item:
        return jsonify({'error': 'Item not found'}), 404

    plaid_service = PlaidService()
    success, error = plaid_service.remove_item(item_id)

    if error:
        return jsonify({'error': error}), 400

    return jsonify({'message': 'Bank unlinked successfully'}), 200
