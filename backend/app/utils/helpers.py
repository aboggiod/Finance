"""
Helper Functions
"""
import os
import uuid
from datetime import date, datetime, timedelta
from flask import current_app


def parse_date_fields(data, fields):
    """
    Parse date fields from strings to date objects

    Args:
        data: Dictionary containing data
        fields: List of field names that should be parsed as dates

    Returns:
        dict: Data with parsed date fields
    """
    for field in fields:
        if field in data and data[field]:
            value = data[field]
            if isinstance(value, str):
                try:
                    data[field] = datetime.strptime(value, '%Y-%m-%d').date()
                except ValueError:
                    # If parsing fails, leave as is
                    pass
    return data


def allowed_file(filename):
    """
    Check if file extension is allowed

    Args:
        filename: Filename to check

    Returns:
        bool: True if allowed
    """
    if not filename or '.' not in filename:
        return False

    ext = filename.rsplit('.', 1)[1].lower()
    allowed = current_app.config.get('ALLOWED_EXTENSIONS', [])

    return ext in allowed


def generate_filename(original_filename):
    """
    Generate a unique filename

    Args:
        original_filename: Original filename

    Returns:
        str: Unique filename
    """
    ext = original_filename.rsplit('.', 1)[1].lower() if '.' in original_filename else 'bin'
    unique_name = f"{uuid.uuid4().hex}.{ext}"
    return unique_name


def calculate_checkpoints(mode='1-10-20', count=3, custom_days=None, start_date=None):
    """
    Calculate checkpoint dates

    Args:
        mode: Checkpoint mode (1-10-20, nys-payroll, custom)
        count: Number of checkpoints to generate
        custom_days: Custom days for custom mode
        start_date: Start date for nys-payroll mode

    Returns:
        list: List of checkpoint dates
    """
    today = date.today()
    checkpoints = []

    if mode == '1-10-20':
        # Original 1/10/20 checkpoints
        checkpoint_days = [1, 10, 20]
        for month_offset in range(6):
            target_date = today + timedelta(days=month_offset * 30)
            year = target_date.year
            month = target_date.month

            for day in checkpoint_days:
                try:
                    checkpoint_date = date(year, month, day)
                    if checkpoint_date >= today:
                        checkpoints.append(checkpoint_date)
                except ValueError:
                    pass

    elif mode == 'nys-payroll':
        # NYS payroll dates
        nys_dates = [
            date(2025, 1, 1), date(2025, 1, 15), date(2025, 1, 29),
            date(2025, 2, 12), date(2025, 2, 26),
            date(2025, 3, 12), date(2025, 3, 26),
            date(2025, 4, 9), date(2025, 4, 23),
            date(2025, 5, 7), date(2025, 5, 21),
            date(2025, 6, 4), date(2025, 6, 18),
            date(2025, 7, 2), date(2025, 7, 16), date(2025, 7, 30),
            date(2025, 8, 13), date(2025, 8, 27),
            date(2025, 9, 10), date(2025, 9, 24),
            date(2025, 10, 8), date(2025, 10, 22),
            date(2025, 11, 5), date(2025, 11, 19),
            date(2025, 12, 3), date(2025, 12, 17), date(2025, 12, 31)
        ]

        for d in nys_dates:
            if d >= today:
                checkpoints.append(d)

    elif mode == 'custom' and custom_days:
        # Custom days
        import json
        days = json.loads(custom_days) if isinstance(custom_days, str) else custom_days

        for month_offset in range(6):
            target_date = today + timedelta(days=month_offset * 30)
            year = target_date.year
            month = target_date.month

            for day in days:
                try:
                    checkpoint_date = date(year, month, int(day))
                    if checkpoint_date >= today:
                        checkpoints.append(checkpoint_date)
                except ValueError:
                    pass

    # Sort and return requested count
    checkpoints.sort()
    return checkpoints[:count]


def format_currency(amount, currency='USD'):
    """
    Format amount as currency

    Args:
        amount: Amount to format
        currency: Currency code

    Returns:
        str: Formatted currency string
    """
    if currency == 'USD':
        return f"${float(amount):,.2f}"
    else:
        return f"{float(amount):,.2f} {currency}"


def get_client_ip(request):
    """
    Get client IP address from request

    Args:
        request: Flask request object

    Returns:
        str: IP address
    """
    if request.headers.get('X-Forwarded-For'):
        return request.headers.get('X-Forwarded-For').split(',')[0]
    elif request.headers.get('X-Real-IP'):
        return request.headers.get('X-Real-IP')
    else:
        return request.remote_addr
