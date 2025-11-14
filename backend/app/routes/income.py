"""Income Routes"""
from datetime import datetime
from flask import Blueprint, request, jsonify
from ..utils.decorators import jwt_required_with_user
from ..models import db, Income, RecurringIncome

bp = Blueprint('income', __name__)

@bp.route('', methods=['GET'])
@jwt_required_with_user
def get_income(current_user):
    income = Income.query.filter_by(user_id=current_user.id).all()
    return jsonify({'income': [i.to_dict() for i in income]}), 200

@bp.route('', methods=['POST'])
@jwt_required_with_user
def create_income(current_user):
    data = request.get_json()

    # Parse date fields if provided as strings
    date_expected = data.get('date_expected')
    if date_expected and isinstance(date_expected, str):
        data['date_expected'] = datetime.strptime(date_expected, '%Y-%m-%d').date()

    date_received = data.get('date_received')
    if date_received and isinstance(date_received, str):
        data['date_received'] = datetime.strptime(date_received, '%Y-%m-%d').date()

    income = Income(
        user_id=current_user.id,
        source=data.get('source'),
        amount=data.get('amount'),
        date_expected=data.get('date_expected'),
        date_received=data.get('date_received'),
        status=data.get('status', 'pending'),
        notes=data.get('notes')
    )
    db.session.add(income)
    db.session.commit()
    return jsonify({'income': income.to_dict()}), 201

@bp.route('/recurring', methods=['GET'])
@jwt_required_with_user
def get_recurring_income(current_user):
    recurring = RecurringIncome.query.filter_by(user_id=current_user.id).all()
    return jsonify({'recurring_income': [r.to_dict() for r in recurring]}), 200

@bp.route('/recurring', methods=['POST'])
@jwt_required_with_user
def create_recurring_income(current_user):
    data = request.get_json()

    # Parse date fields if provided as strings
    start_date = data.get('start_date')
    if start_date and isinstance(start_date, str):
        data['start_date'] = datetime.strptime(start_date, '%Y-%m-%d').date()

    end_date = data.get('end_date')
    if end_date and isinstance(end_date, str):
        data['end_date'] = datetime.strptime(end_date, '%Y-%m-%d').date()

    recurring = RecurringIncome(
        user_id=current_user.id,
        source=data.get('source'),
        amount=data.get('amount'),
        frequency=data.get('frequency'),
        start_date=data.get('start_date'),
        end_date=data.get('end_date'),
        day_of_month=data.get('day_of_month'),
        day_of_week=data.get('day_of_week')
    )
    db.session.add(recurring)
    db.session.commit()
    return jsonify({'recurring_income': recurring.to_dict()}), 201
