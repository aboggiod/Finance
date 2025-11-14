"""
Authentication Routes
"""
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity, create_access_token

from ..services.auth_service import AuthService
from ..utils.validators import validate_email, validate_password
from ..utils.helpers import get_client_ip

bp = Blueprint('auth', __name__)


@bp.route('/register', methods=['POST'])
def register():
    """Register a new user"""
    data = request.get_json()

    # Validate required fields
    email = data.get('email', '').strip()
    username = data.get('username', '').strip()
    password = data.get('password', '')

    if not email or not username or not password:
        return jsonify({'error': 'Email, username, and password are required'}), 400

    # Validate email
    valid, error = validate_email(email)
    if not valid:
        return jsonify({'error': error}), 400

    # Validate password
    valid, error = validate_password(password)
    if not valid:
        return jsonify({'error': error}), 400

    # Register user
    user, error = AuthService.register_user(
        email=email,
        username=username,
        password=password,
        first_name=data.get('first_name'),
        last_name=data.get('last_name')
    )

    if error:
        return jsonify({'error': error}), 400

    # Send welcome email
    from ..services.email_service import EmailService
    EmailService.send_welcome_email(user)

    return jsonify({
        'message': 'User registered successfully',
        'user': user.to_dict()
    }), 201


@bp.route('/login', methods=['POST'])
def login():
    """Login user"""
    data = request.get_json()

    email_or_username = data.get('email_or_username', '').strip()
    password = data.get('password', '')

    if not email_or_username or not password:
        return jsonify({'error': 'Email/username and password are required'}), 400

    # Get client info
    ip_address = get_client_ip(request)
    user_agent = request.headers.get('User-Agent', '')

    # Attempt login
    user, tokens, error = AuthService.login_user(
        email_or_username,
        password,
        ip_address,
        user_agent
    )

    if error:
        return jsonify({'error': error}), 401

    if tokens.get('requires_2fa'):
        return jsonify({
            'requires_2fa': True,
            'user_id': user.id,
            'message': 'Please provide 2FA code'
        }), 200

    return jsonify({
        'message': 'Login successful',
        'user': user.to_dict(),
        'access_token': tokens['access_token'],
        'refresh_token': tokens['refresh_token']
    }), 200


@bp.route('/verify-2fa', methods=['POST'])
def verify_2fa():
    """Verify 2FA code and complete login"""
    data = request.get_json()

    user_id = data.get('user_id')
    totp_code = data.get('code', '').strip()

    if not user_id or not totp_code:
        return jsonify({'error': 'User ID and code are required'}), 400

    # Get client info
    ip_address = get_client_ip(request)
    user_agent = request.headers.get('User-Agent', '')

    # Verify 2FA
    tokens, error = AuthService.verify_2fa_and_login(
        user_id,
        totp_code,
        ip_address,
        user_agent
    )

    if error:
        return jsonify({'error': error}), 401

    from ..models import User
    user = User.query.get(user_id)

    return jsonify({
        'message': 'Login successful',
        'user': user.to_dict(),
        'access_token': tokens['access_token'],
        'refresh_token': tokens['refresh_token']
    }), 200


@bp.route('/enable-2fa', methods=['POST'])
@jwt_required()
def enable_2fa():
    """Enable 2FA for user"""
    user_id = get_jwt_identity()

    secret, qr_code, error = AuthService.enable_2fa(user_id)

    if error:
        return jsonify({'error': error}), 400

    return jsonify({
        'message': '2FA setup initiated. Please scan QR code and verify.',
        'secret': secret,
        'qr_code': qr_code
    }), 200


@bp.route('/confirm-2fa', methods=['POST'])
@jwt_required()
def confirm_2fa():
    """Confirm and activate 2FA"""
    user_id = get_jwt_identity()
    data = request.get_json()

    totp_code = data.get('code', '').strip()

    if not totp_code:
        return jsonify({'error': 'Code is required'}), 400

    success, error = AuthService.confirm_2fa(user_id, totp_code)

    if error:
        return jsonify({'error': error}), 400

    return jsonify({'message': '2FA enabled successfully'}), 200


@bp.route('/disable-2fa', methods=['POST'])
@jwt_required()
def disable_2fa():
    """Disable 2FA"""
    user_id = get_jwt_identity()
    data = request.get_json()

    password = data.get('password', '')

    if not password:
        return jsonify({'error': 'Password is required'}), 400

    success, error = AuthService.disable_2fa(user_id, password)

    if error:
        return jsonify({'error': error}), 400

    return jsonify({'message': '2FA disabled successfully'}), 200


@bp.route('/refresh', methods=['POST'])
@jwt_required(refresh=True)
def refresh():
    """Refresh access token"""
    user_id = get_jwt_identity()
    access_token = create_access_token(identity=user_id)

    return jsonify({'access_token': access_token}), 200


@bp.route('/me', methods=['GET'])
@jwt_required()
def get_current_user():
    """Get current user info"""
    user_id = get_jwt_identity()

    from ..models import User
    user = User.query.get(user_id)

    if not user:
        return jsonify({'error': 'User not found'}), 404

    return jsonify({'user': user.to_dict()}), 200


@bp.route('/login-history', methods=['GET'])
@jwt_required()
def get_login_history():
    """Get login history"""
    user_id = get_jwt_identity()

    history = AuthService.get_login_history(user_id, limit=20)

    return jsonify({
        'history': [{
            'id': h.id,
            'login_at': h.login_at.isoformat(),
            'ip_address': h.ip_address,
            'success': h.success,
            'failure_reason': h.failure_reason
        } for h in history]
    }), 200
