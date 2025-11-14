"""
Input Validators
"""
import re
try:
    from email_validator import validate_email as email_validate, EmailNotValidError
    EMAIL_VALIDATOR_AVAILABLE = True
except ImportError:
    EMAIL_VALIDATOR_AVAILABLE = False


def validate_email(email):
    """
    Validate email address

    Args:
        email: Email address

    Returns:
        tuple: (is_valid, error_message)
    """
    if EMAIL_VALIDATOR_AVAILABLE:
        try:
            email_validate(email)
            return True, None
        except EmailNotValidError as e:
            return False, str(e)
    else:
        # Basic regex validation
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        if re.match(pattern, email):
            return True, None
        else:
            return False, 'Invalid email format'


def validate_password(password):
    """
    Validate password strength

    Args:
        password: Password string

    Returns:
        tuple: (is_valid, error_message)
    """
    if len(password) < 8:
        return False, 'Password must be at least 8 characters'

    if not re.search(r'[A-Z]', password):
        return False, 'Password must contain at least one uppercase letter'

    if not re.search(r'[a-z]', password):
        return False, 'Password must contain at least one lowercase letter'

    if not re.search(r'[0-9]', password):
        return False, 'Password must contain at least one number'

    return True, None


def validate_amount(amount):
    """
    Validate monetary amount

    Args:
        amount: Amount to validate

    Returns:
        tuple: (is_valid, error_message)
    """
    try:
        amount_float = float(amount)
        if amount_float < 0:
            return False, 'Amount cannot be negative'
        if amount_float > 1000000000:  # $1 billion max
            return False, 'Amount is too large'
        return True, None
    except (TypeError, ValueError):
        return False, 'Invalid amount format'


def sanitize_string(value, max_length=None):
    """
    Sanitize string input

    Args:
        value: String value
        max_length: Maximum length

    Returns:
        str: Sanitized string
    """
    if not value:
        return ''

    # Strip whitespace
    sanitized = str(value).strip()

    # Remove null bytes
    sanitized = sanitized.replace('\x00', '')

    # Truncate if needed
    if max_length and len(sanitized) > max_length:
        sanitized = sanitized[:max_length]

    return sanitized
