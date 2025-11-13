"""
Utility functions for SurplusClaims Investment Platform
"""

import uuid
import secrets
import string
from datetime import datetime, timedelta
from decimal import Decimal, ROUND_HALF_UP
import math


def generate_unique_id(prefix='', length=8):
    """
    Generate a unique identifier with optional prefix

    Args:
        prefix (str): Prefix to add to the ID
        length (int): Length of the random part

    Returns:
        str: Unique identifier
    """
    # Generate random part
    chars = string.ascii_uppercase + string.digits
    random_part = ''.join(secrets.choice(chars) for _ in range(length))

    # Combine with prefix
    if prefix:
        return f"{prefix}{random_part}"
    return random_part


def generate_secure_token(length=32):
    """
    Generate a cryptographically secure random token

    Args:
        length (int): Token length

    Returns:
        str: Secure random token
    """
    alphabet = string.ascii_letters + string.digits
    return ''.join(secrets.choice(alphabet) for _ in range(length))


def calculate_compound_interest(principal, rate, time_periods, compounds_per_year=1):
    """
    Calculate compound interest

    Args:
        principal (Decimal): Initial principal amount
        rate (float): Annual interest rate as percentage
        time_periods (float): Time in years
        compounds_per_year (int): Number of times interest compounds per year

    Returns:
        Decimal: Final amount after compound interest
    """
    if principal <= 0 or rate <= 0 or time_periods <= 0:
        return principal

    # Convert rate to decimal
    rate_decimal = Decimal(str(rate / 100))

    # Calculate compound interest
    amount = principal * (
        (1 + rate_decimal / compounds_per_year) ** (compounds_per_year * time_periods)
    )

    return amount.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)


def calculate_roi(initial_investment, final_value):
    """
    Calculate Return on Investment (ROI) percentage

    Args:
        initial_investment (Decimal): Initial investment amount
        final_value (Decimal): Final value

    Returns:
        float: ROI percentage
    """
    if initial_investment == 0:
        return 0.0

    roi = ((final_value - initial_investment) / initial_investment) * 100
    return round(roi, 2)


def format_currency(amount, currency='USD'):
    """
    Format currency amount

    Args:
        amount (Decimal): Amount to format
        currency (str): Currency code

    Returns:
        str: Formatted currency string
    """
    if not isinstance(amount, Decimal):
        amount = Decimal(str(amount))

    # Format with 2 decimal places
    formatted_amount = f"{amount:,.2f}"

    return f"${formatted_amount}" if currency == 'USD' else f"{formatted_amount} {currency}"


def calculate_age(date_of_birth):
    """
    Calculate age from date of birth

    Args:
        date_of_birth (datetime): Date of birth

    Returns:
        int: Age in years
    """
    today = datetime.now().date()
    age = today.year - date_of_birth.year - (
        (today.month, today.day) < (date_of_birth.month, date_of_birth.day)
    )
    return age


def validate_email_format(email):
    """
    Basic email format validation

    Args:
        email (str): Email address

    Returns:
        bool: True if valid format, False otherwise
    """
    import re
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None


def calculate_payment_schedule(principal, annual_rate, term_months, payment_day=1):
    """
    Calculate payment schedule for an investment/loan

    Args:
        principal (Decimal): Principal amount
        annual_rate (float): Annual interest rate as percentage
        term_months (int): Term in months
        payment_day (int): Day of month for payments

    Returns:
        list: List of payment schedules
    """
    if principal <= 0 or annual_rate <= 0 or term_months <= 0:
        return []

    monthly_rate = annual_rate / 12 / 100

    # Calculate monthly payment using loan formula
    if monthly_rate > 0:
        monthly_payment = principal * (
            monthly_rate * (1 + monthly_rate) ** term_months
        ) / ((1 + monthly_rate) ** term_months - 1)
    else:
        monthly_payment = principal / term_months

    payment_schedule = []
    remaining_balance = principal
    start_date = datetime.now().replace(day=payment_day)

    for month in range(1, term_months + 1):
        # Calculate interest for this month
        interest_payment = remaining_balance * (monthly_rate / 100)

        # Calculate principal payment
        principal_payment = monthly_payment - interest_payment

        # Update remaining balance
        remaining_balance -= principal_payment

        # Ensure we don't go below zero due to rounding
        if remaining_balance < 0.01:
            remaining_balance = Decimal('0')
            principal_payment += remaining_balance

        # Calculate payment date
        payment_date = start_date + timedelta(days=30 * month)

        payment_schedule.append({
            'month': month,
            'payment_date': payment_date,
            'payment_amount': monthly_payment.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP),
            'principal_payment': principal_payment.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP),
            'interest_payment': interest_payment.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP),
            'remaining_balance': remaining_balance.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
        })

        if remaining_balance <= 0:
            break

    return payment_schedule


def generate_reference_number(prefix='REF'):
    """
    Generate a unique reference number

    Args:
        prefix (str): Prefix for the reference number

    Returns:
        str: Unique reference number
    """
    timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
    random_part = ''.join(secrets.choice(string.digits) for _ in range(4))
    return f"{prefix}{timestamp}{random_part}"


def mask_sensitive_data(data, mask_char='*', visible_chars=4):
    """
    Mask sensitive data showing only last few characters

    Args:
        data (str): Data to mask
        mask_char (str): Character to use for masking
        visible_chars (int): Number of characters to remain visible

    Returns:
        str: Masked data
    """
    if not data or len(data) <= visible_chars:
        return mask_char * len(data) if data else ''

    visible_part = data[-visible_chars:]
    masked_part = mask_char * (len(data) - visible_chars)

    return masked_part + visible_part


def calculate_risk_score(investment_amount, user_age, investment_duration_months, risk_level):
    """
    Calculate risk score for an investment

    Args:
        investment_amount (Decimal): Investment amount
        user_age (int): User age
        investment_duration_months (int): Investment duration in months
        risk_level (str): Risk level (low, medium, high)

    Returns:
        int: Risk score (1-10)
    """
    score = 5  # Base score

    # Adjust for investment amount (higher amount = higher risk)
    if investment_amount > 100000:
        score += 2
    elif investment_amount > 50000:
        score += 1

    # Adjust for user age (younger = can take more risk)
    if user_age < 30:
        score += 1
    elif user_age > 60:
        score -= 1

    # Adjust for duration (longer = higher risk)
    if investment_duration_months > 60:
        score += 2
    elif investment_duration_months > 24:
        score += 1

    # Adjust for risk level
    risk_multipliers = {'low': -2, 'medium': 0, 'high': 2}
    score += risk_multipliers.get(risk_level.lower(), 0)

    # Ensure score is within bounds
    return max(1, min(10, score))


def sanitize_filename(filename):
    """
    Sanitize filename for secure storage

    Args:
        filename (str): Original filename

    Returns:
        str: Sanitized filename
    """
    import os

    # Remove path components
    filename = os.path.basename(filename)

    # Remove potentially dangerous characters
    import re
    filename = re.sub(r'[^\w\-_\.]', '', filename)

    # Limit length
    if len(filename) > 255:
        name, ext = os.path.splitext(filename)
        filename = name[:255 - len(ext)] + ext

    return filename


def paginate_queryset(queryset, page=1, page_size=20):
    """
    Paginate a Django queryset

    Args:
        queryset: Django queryset
        page (int): Page number (1-based)
        page_size (int): Number of items per page

    Returns:
        dict: Paginated result with metadata
    """
    from django.core.paginator import Paginator

    paginator = Paginator(queryset, page_size)

    try:
        page_obj = paginator.page(page)
    except:
        page_obj = paginator.page(1)

    return {
        'items': list(page_obj.object_list),
        'pagination': {
            'current_page': page_obj.number,
            'total_pages': paginator.num_pages,
            'total_items': paginator.count,
            'has_next': page_obj.has_next(),
            'has_previous': page_obj.has_previous(),
            'page_size': page_size
        }
    }


def calculate_tax_on_gains(profit, tax_rate=0.25):
    """
    Calculate tax on investment gains

    Args:
        profit (Decimal): Profit amount
        tax_rate (float): Tax rate as decimal

    Returns:
        Decimal: Tax amount
    """
    if profit <= 0:
        return Decimal('0')

    tax_amount = profit * Decimal(str(tax_rate))
    return tax_amount.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)