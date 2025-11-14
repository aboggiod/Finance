"""
Bills Routes
"""
from datetime import datetime
from flask import Blueprint, request, jsonify
from ..utils.decorators import jwt_required_with_user
from ..models import db, Bill, PastDueInstance

bp = Blueprint('bills', __name__)


@bp.route('', methods=['GET'])
@jwt_required_with_user
def get_bills(current_user):
    """Get all bills for user"""
    bills = Bill.query.filter_by(user_id=current_user.id).all()
    return jsonify({'bills': [b.to_dict() for b in bills]}), 200


@bp.route('/<int:bill_id>', methods=['GET'])
@jwt_required_with_user
def get_bill(current_user, bill_id):
    """Get single bill"""
    bill = Bill.query.filter_by(id=bill_id, user_id=current_user.id).first()
    if not bill:
        return jsonify({'error': 'Bill not found'}), 404
    return jsonify({'bill': bill.to_dict()}), 200


@bp.route('', methods=['POST'])
@jwt_required_with_user
def create_bill(current_user):
    """Create new bill"""
    data = request.get_json()

    # Parse due_date if provided as string
    due_date = data.get('due_date')
    if due_date and isinstance(due_date, str):
        due_date = datetime.strptime(due_date, '%Y-%m-%d').date()

    # Parse last_paid_date if provided as string
    last_paid_date = data.get('last_paid_date')
    if last_paid_date and isinstance(last_paid_date, str):
        last_paid_date = datetime.strptime(last_paid_date, '%Y-%m-%d').date()

    bill = Bill(
        user_id=current_user.id,
        name=data.get('name'),
        emoji=data.get('emoji'),
        category=data.get('category'),
        amount=data.get('amount'),
        due_day=data.get('due_day'),
        due_date=due_date,
        frequency=data.get('frequency', 'monthly'),
        autopay=data.get('autopay', False),
        last_paid_date=last_paid_date,
        notes=data.get('notes')
    )

    db.session.add(bill)
    db.session.commit()

    return jsonify({'message': 'Bill created', 'bill': bill.to_dict()}), 201


@bp.route('/<int:bill_id>', methods=['PUT'])
@jwt_required_with_user
def update_bill(current_user, bill_id):
    """Update bill"""
    bill = Bill.query.filter_by(id=bill_id, user_id=current_user.id).first()
    if not bill:
        return jsonify({'error': 'Bill not found'}), 404

    data = request.get_json()

    if 'name' in data:
        bill.name = data['name']
    if 'emoji' in data:
        bill.emoji = data['emoji']
    if 'category' in data:
        bill.category = data['category']
    if 'amount' in data:
        bill.amount = data['amount']
    if 'due_day' in data:
        bill.due_day = data['due_day']
    if 'due_date' in data:
        due_date = data['due_date']
        if isinstance(due_date, str):
            due_date = datetime.strptime(due_date, '%Y-%m-%d').date()
        bill.due_date = due_date
    if 'last_paid_date' in data:
        last_paid_date = data['last_paid_date']
        if isinstance(last_paid_date, str):
            last_paid_date = datetime.strptime(last_paid_date, '%Y-%m-%d').date()
        bill.last_paid_date = last_paid_date
    if 'frequency' in data:
        bill.frequency = data['frequency']
    if 'status' in data:
        bill.status = data['status']
    if 'autopay' in data:
        bill.autopay = data['autopay']
    if 'notes' in data:
        bill.notes = data['notes']

    db.session.commit()

    return jsonify({'message': 'Bill updated', 'bill': bill.to_dict()}), 200


@bp.route('/<int:bill_id>', methods=['DELETE'])
@jwt_required_with_user
def delete_bill(current_user, bill_id):
    """Delete bill"""
    bill = Bill.query.filter_by(id=bill_id, user_id=current_user.id).first()
    if not bill:
        return jsonify({'error': 'Bill not found'}), 404

    db.session.delete(bill)
    db.session.commit()

    return jsonify({'message': 'Bill deleted'}), 200


@bp.route('/<int:bill_id>/past-due', methods=['GET', 'POST'])
@jwt_required_with_user
def manage_past_due(current_user, bill_id):
    """Get or create past due instances"""
    bill = Bill.query.filter_by(id=bill_id, user_id=current_user.id).first()
    if not bill:
        return jsonify({'error': 'Bill not found'}), 404

    if request.method == 'GET':
        instances = bill.past_due_instances
        return jsonify({'instances': [i.to_dict() for i in instances]}), 200
    else:
        data = request.get_json()
        instance = PastDueInstance(
            bill_id=bill_id,
            period=data['period'],
            amount=data['amount']
        )
        db.session.add(instance)
        db.session.commit()
        return jsonify({'message': 'Past due instance added'}), 201
