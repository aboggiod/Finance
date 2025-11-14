"""
Authentication Service
Handles user registration, login, JWT tokens, and 2FA
"""
from flask_bcrypt import Bcrypt
from flask_jwt_extended import create_access_token, create_refresh_token
import pyotp
import qrcode
from io import BytesIO
import base64
from datetime import datetime, timedelta
import pytz

from ..models import db, User, UserSettings, LoginHistory

bcrypt = Bcrypt()


class AuthService:
    """Authentication service"""

    @staticmethod
    def hash_password(password):
        """Hash a password"""
        return bcrypt.generate_password_hash(password).decode('utf-8')

    @staticmethod
    def verify_password(password_hash, password):
        """Verify a password against hash"""
        return bcrypt.check_password_hash(password_hash, password)

    @staticmethod
    def register_user(email, username, password, first_name=None, last_name=None):
        """
        Register a new user

        Args:
            email: User email
            username: Username
            password: Plain text password
            first_name: Optional first name
            last_name: Optional last name

        Returns:
            tuple: (user, error_message)
        """
        # Check if user exists
        if User.query.filter_by(email=email).first():
            return None, 'Email already registered'

        if User.query.filter_by(username=username).first():
            return None, 'Username already taken'

        # Create user
        user = User(
            email=email,
            username=username,
            password_hash=AuthService.hash_password(password),
            first_name=first_name,
            last_name=last_name,
            is_active=True,
            is_verified=False  # Require email verification in production
        )

        db.session.add(user)
        db.session.flush()  # Get user ID

        # Create default settings
        settings = UserSettings(
            user_id=user.id,
            monthly_income=0,
            cushion_amount=500,
            account_balance=0
        )
        db.session.add(settings)

        try:
            db.session.commit()
            return user, None
        except Exception as e:
            db.session.rollback()
            return None, str(e)

    @staticmethod
    def login_user(email_or_username, password, ip_address=None, user_agent=None):
        """
        Authenticate user and create tokens

        Args:
            email_or_username: Email or username
            password: Plain text password
            ip_address: IP address of request
            user_agent: User agent string

        Returns:
            tuple: (user, tokens_dict, error_message)
        """
        # Find user
        user = User.query.filter(
            (User.email == email_or_username) | (User.username == email_or_username)
        ).first()

        if not user:
            return None, None, 'Invalid credentials'

        # Check if account is locked
        if user.locked_until and user.locked_until > datetime.now(pytz.UTC):
            return None, None, 'Account is temporarily locked. Try again later.'

        # Verify password
        if not AuthService.verify_password(user.password_hash, password):
            # Increment failed attempts
            user.failed_login_attempts += 1

            # Lock account after 5 failed attempts
            if user.failed_login_attempts >= 5:
                user.locked_until = datetime.now(pytz.UTC) + timedelta(minutes=30)
                db.session.commit()
                return None, None, 'Too many failed attempts. Account locked for 30 minutes.'

            db.session.commit()

            # Log failed attempt
            AuthService._log_login(user.id, False, 'Invalid password', ip_address, user_agent)

            return None, None, 'Invalid credentials'

        # Check if account is active
        if not user.is_active:
            return None, None, 'Account is deactivated'

        # Reset failed attempts
        user.failed_login_attempts = 0
        user.last_login_at = datetime.now(pytz.UTC)
        user.last_login_ip = ip_address

        # Check if 2FA is enabled
        if user.two_factor_enabled:
            # Don't create full tokens yet, return special 2FA pending status
            db.session.commit()
            return user, {'requires_2fa': True}, None

        # Create tokens
        access_token = create_access_token(identity=user.id)
        refresh_token = create_refresh_token(identity=user.id)

        db.session.commit()

        # Log successful login
        AuthService._log_login(user.id, True, None, ip_address, user_agent)

        return user, {
            'access_token': access_token,
            'refresh_token': refresh_token,
            'requires_2fa': False
        }, None

    @staticmethod
    def verify_2fa_and_login(user_id, totp_code, ip_address=None, user_agent=None):
        """
        Verify 2FA code and create tokens

        Args:
            user_id: User ID
            totp_code: 6-digit TOTP code
            ip_address: IP address
            user_agent: User agent

        Returns:
            tuple: (tokens_dict, error_message)
        """
        user = User.query.get(user_id)
        if not user or not user.two_factor_enabled:
            return None, 'Invalid request'

        # Verify TOTP
        totp = pyotp.TOTP(user.two_factor_secret)
        if not totp.verify(totp_code, valid_window=1):
            AuthService._log_login(user_id, False, 'Invalid 2FA code', ip_address, user_agent)
            return None, 'Invalid 2FA code'

        # Create tokens
        access_token = create_access_token(identity=user.id)
        refresh_token = create_refresh_token(identity=user.id)

        # Log successful login
        AuthService._log_login(user_id, True, None, ip_address, user_agent)

        return {
            'access_token': access_token,
            'refresh_token': refresh_token
        }, None

    @staticmethod
    def enable_2fa(user_id):
        """
        Enable 2FA for user

        Args:
            user_id: User ID

        Returns:
            tuple: (secret, qr_code_base64, error_message)
        """
        user = User.query.get(user_id)
        if not user:
            return None, None, 'User not found'

        # Generate secret
        secret = pyotp.random_base32()
        user.two_factor_secret = secret

        # Generate QR code
        totp = pyotp.TOTP(secret)
        provisioning_uri = totp.provisioning_uri(
            name=user.email,
            issuer_name='Financial Dashboard'
        )

        # Create QR code image
        qr = qrcode.QRCode(version=1, box_size=10, border=5)
        qr.add_data(provisioning_uri)
        qr.make(fit=True)

        img = qr.make_image(fill_color="black", back_color="white")

        # Convert to base64
        buffer = BytesIO()
        img.save(buffer, format='PNG')
        qr_code_base64 = base64.b64encode(buffer.getvalue()).decode()

        # Don't enable yet - wait for verification
        db.session.commit()

        return secret, qr_code_base64, None

    @staticmethod
    def confirm_2fa(user_id, totp_code):
        """
        Confirm and activate 2FA

        Args:
            user_id: User ID
            totp_code: 6-digit TOTP code

        Returns:
            tuple: (success, error_message)
        """
        user = User.query.get(user_id)
        if not user or not user.two_factor_secret:
            return False, 'Invalid request'

        # Verify code
        totp = pyotp.TOTP(user.two_factor_secret)
        if not totp.verify(totp_code, valid_window=1):
            return False, 'Invalid code'

        # Activate 2FA
        user.two_factor_enabled = True
        db.session.commit()

        return True, None

    @staticmethod
    def disable_2fa(user_id, password):
        """
        Disable 2FA

        Args:
            user_id: User ID
            password: User password for verification

        Returns:
            tuple: (success, error_message)
        """
        user = User.query.get(user_id)
        if not user:
            return False, 'User not found'

        # Verify password
        if not AuthService.verify_password(user.password_hash, password):
            return False, 'Invalid password'

        # Disable 2FA
        user.two_factor_enabled = False
        user.two_factor_secret = None
        db.session.commit()

        return True, None

    @staticmethod
    def _log_login(user_id, success, failure_reason, ip_address, user_agent):
        """Log login attempt"""
        log = LoginHistory(
            user_id=user_id,
            success=success,
            failure_reason=failure_reason,
            ip_address=ip_address,
            user_agent=user_agent
        )
        db.session.add(log)
        db.session.commit()

    @staticmethod
    def get_login_history(user_id, limit=20):
        """Get user login history"""
        return LoginHistory.query.filter_by(user_id=user_id)\
            .order_by(LoginHistory.login_at.desc())\
            .limit(limit)\
            .all()
