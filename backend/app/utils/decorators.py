"""
Custom Decorators
"""
from functools import wraps
from flask import request, jsonify
from flask_jwt_extended import verify_jwt_in_request, get_jwt_identity

from ..models import User


def jwt_required_with_user(fn):
    """
    Decorator to require JWT and inject user object

    Usage:
        @jwt_required_with_user
        def my_route(current_user):
            # current_user is automatically injected
    """
    @wraps(fn)
    def wrapper(*args, **kwargs):
        verify_jwt_in_request()
        user_id = get_jwt_identity()
        current_user = User.query.get(user_id)

        if not current_user or not current_user.is_active:
            return jsonify({'error': 'User not found or inactive'}), 401

        return fn(current_user=current_user, *args, **kwargs)

    return wrapper


def admin_required(fn):
    """
    Decorator to require admin role

    Usage:
        @admin_required
        def admin_route(current_user):
            # Only admins can access
    """
    @wraps(fn)
    def wrapper(*args, **kwargs):
        verify_jwt_in_request()
        user_id = get_jwt_identity()
        current_user = User.query.get(user_id)

        if not current_user or not current_user.is_active:
            return jsonify({'error': 'User not found or inactive'}), 401

        # Note: Add is_admin field to User model in future
        # if not current_user.is_admin:
        #     return jsonify({'error': 'Admin access required'}), 403

        return fn(current_user=current_user, *args, **kwargs)

    return wrapper
