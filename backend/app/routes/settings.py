"""Settings Routes"""
from flask import Blueprint, request, jsonify
from ..utils.decorators import jwt_required_with_user
from ..models import db

bp = Blueprint('settings', __name__)

@bp.route('', methods=['GET'])
@jwt_required_with_user
def get_settings(current_user):
    settings = current_user.settings
    if not settings:
        return jsonify({'error': 'Settings not found'}), 404
    return jsonify({'settings': settings.to_dict()}), 200

@bp.route('', methods=['PUT'])
@jwt_required_with_user
def update_settings(current_user):
    settings = current_user.settings
    if not settings:
        return jsonify({'error': 'Settings not found'}), 404

    data = request.get_json()
    for key, value in data.items():
        if hasattr(settings, key):
            setattr(settings, key, value)

    db.session.commit()
    return jsonify({'message': 'Settings updated', 'settings': settings.to_dict()}), 200
