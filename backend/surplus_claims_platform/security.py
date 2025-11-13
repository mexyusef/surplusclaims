"""
Security settings and utilities for SurplusClaims Investment Platform
"""

import re
import hashlib
import hmac
import time
from django.utils.crypto import constant_time_compare
from django.conf import settings
from django.core.exceptions import SuspiciousOperation
import logging

logger = logging.getLogger(__name__)


class SecurityHeadersMiddleware:
    """
    Middleware to add security headers to HTTP responses
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)

        # Add security headers
        response['X-Content-Type-Options'] = 'nosniff'
        response['X-Frame-Options'] = 'DENY'
        response['X-XSS-Protection'] = '1; mode=block'
        response['Referrer-Policy'] = 'strict-origin-when-cross-origin'
        response['Permissions-Policy'] = (
            'geolocation=(), microphone=(), camera=(), payment=(), usb=(), '
            'magnetometer=(), gyroscope=(), accelerometer=(), autoplay=(), '
            'encrypted-media=(), fullscreen=(), picture-in-picture=(), '
            'speaker=(), midi=(), vr=(), xr=(), '
            'interest-cohort=(), browsing-topics=(), '
            'download-without-user-activation=(), forms-submissions=(), '
            'idle-detection=(), serial=(), sync-xhr=(), '
            'window-management=(),'
        )

        # HTTPS enforcement in production
        if not settings.DEBUG:
            response['Strict-Transport-Security'] = (
                'max-age=31536000; includeSubDomains; preload'
            )
            response['Content-Security-Policy'] = (
                "default-src 'self'; "
                "script-src 'self' 'unsafe-inline' 'unsafe-eval' https://cdn.jsdelivr.net https://cdnjs.cloudflare.com; "
                "style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; "
                "font-src 'self' https://fonts.gstatic.com; "
                "img-src 'self' data: https:; "
                "connect-src 'self' https://api.stripe.com https://js.stripe.com; "
                "frame-src 'none'; "
                "object-src 'none'; "
                "base-uri 'self'; "
                "form-action 'self';"
            )

        return response


class RateLimitMiddleware:
    """
    Middleware to implement rate limiting
    """

    def __init__(self, get_response):
        self.get_response = get_response
        self.rate_limits = {
            'login': {'requests': 5, 'window': 300},  # 5 requests per 5 minutes
            'register': {'requests': 3, 'window': 3600},  # 3 requests per hour
            'password_reset': {'requests': 3, 'window': 3600},  # 3 requests per hour
            'api': {'requests': 100, 'window': 60},  # 100 requests per minute
        }

    def __call__(self, request):
        # Get client IP
        ip = self._get_client_ip(request)

        # Check rate limits based on request path
        path = request.path_info

        if '/auth/login/' in path:
            limit_key = 'login'
        elif '/auth/register/' in path:
            limit_key = 'register'
        elif '/password-reset/' in path:
            limit_key = 'password_reset'
        elif '/api/' in path:
            limit_key = 'api'
        else:
            return self.get_response(request)

        # Implement rate limiting logic
        if not self._check_rate_limit(ip, limit_key):
            from django.http import HttpResponseTooManyRequests
            return HttpResponseTooManyRequests(
                content="Rate limit exceeded. Please try again later.",
                content_type="text/plain"
            )

        return self.get_response(request)

    def _get_client_ip(self, request):
        """
        Get the real client IP address
        """
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip

    def _check_rate_limit(self, ip, limit_key):
        """
        Check if the IP has exceeded the rate limit
        """
        # This is a simplified implementation
        # In production, you should use Redis or Memcached for rate limiting
        from django.core.cache import cache

        limit_config = self.rate_limits.get(limit_key, {})
        max_requests = limit_config.get('requests', 100)
        window = limit_config.get('window', 60)

        cache_key = f"rate_limit:{limit_key}:{ip}"
        current_requests = cache.get(cache_key, 0)

        if current_requests >= max_requests:
            return False

        # Increment the counter
        cache.set(cache_key, current_requests + 1, window)
        return True


def validate_input(input_string, input_type='general'):
    """
    Validate and sanitize user input
    """
    if not isinstance(input_string, str):
        raise SuspiciousOperation('Invalid input type')

    # Remove potentially harmful characters
    dangerous_chars = ['<', '>', '"', "'", '&', '`', '(', ')', '{', '}', '[', ']', '\\', '|']
    for char in dangerous_chars:
        input_string = input_string.replace(char, '')

    # Length validation
    max_lengths = {
        'general': 1000,
        'email': 254,
        'name': 100,
        'subject': 200,
        'message': 10000,
    }

    max_length = max_lengths.get(input_type, max_lengths['general'])
    if len(input_string) > max_length:
        raise SuspiciousOperation('Input too long')

    return input_string.strip()


def generate_secure_token(length=32):
    """
    Generate a cryptographically secure random token
    """
    import secrets
    import string

    alphabet = string.ascii_letters + string.digits
    return ''.join(secrets.choice(alphabet) for _ in range(length))


def hash_sensitive_data(data, salt=None):
    """
    Hash sensitive data using HMAC-SHA256
    """
    if salt is None:
        salt = settings.SECRET_KEY

    if isinstance(data, str):
        data = data.encode('utf-8')
    elif isinstance(data, bytes):
        pass
    else:
        data = str(data).encode('utf-8')

    if isinstance(salt, str):
        salt = salt.encode('utf-8')

    return hmac.new(salt, data, hashlib.sha256).hexdigest()


def verify_webhook_signature(payload, signature, secret):
    """
    Verify webhook signature for secure callback handling
    """
    expected_signature = hmac.new(
        secret.encode('utf-8'),
        payload,
        hashlib.sha256
    ).hexdigest()

    return constant_time_compare(signature, expected_signature)


def sanitize_filename(filename):
    """
    Sanitize filename to prevent directory traversal attacks
    """
    import os

    # Remove path components
    filename = os.path.basename(filename)

    # Remove potentially dangerous characters
    filename = re.sub(r'[^\w\-_\.]', '', filename)

    # Limit length
    if len(filename) > 255:
        name, ext = os.path.splitext(filename)
        filename = name[:255 - len(ext)] + ext

    return filename


class ContentSecurityPolicyViolationMiddleware:
    """
    Middleware to log CSP violations
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if request.path == '/csp-report':
            # Log CSP violation report
            logger.warning(
                "CSP Violation: %s",
                request.body,
                extra={'request': request}
            )
            from django.http import HttpResponse
            return HttpResponse(status=204)

        return self.get_response(request)


def check_suspicious_activity(request, user=None):
    """
    Check for suspicious activity patterns
    """
    ip = get_client_ip(request)
    user_agent = request.META.get('HTTP_USER_AGENT', '')

    # Check for common attack patterns
    suspicious_patterns = [
        r'<script[^>]*>.*?</script>',  # XSS attempts
        r'union.*select',  # SQL injection attempts
        r'\.\./',  # Directory traversal
        r'base64_decode',  # Obfuscation attempts
        r'eval\s*\(',  # Code execution attempts
    ]

    request_data = str(request.GET) + str(request.POST) + str(request.body)
    request_data_lower = request_data.lower()

    for pattern in suspicious_patterns:
        if re.search(pattern, request_data_lower, re.IGNORECASE):
            logger.warning(
                "Suspicious activity detected from IP %s: %s",
                ip, pattern,
                extra={
                    'request': request,
                    'user': user,
                    'ip_address': ip,
                    'user_agent': user_agent
                }
            )
            return True

    # Check for rapid requests from same IP
    from django.core.cache import cache

    cache_key = f"requests:{ip}:{int(time.time() // 60)}"  # Per minute
    request_count = cache.get(cache_key, 0)

    if request_count > 100:  # More than 100 requests per minute
        logger.warning(
            "High request rate from IP %s: %s requests in last minute",
            ip, request_count,
            extra={
                'request': request,
                'user': user,
                'ip_address': ip
            }
        )
        return True

    cache.set(cache_key, request_count + 1, 60)

    return False


def get_client_ip(request):
    """
    Get the real client IP address from request
    """
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        ip = x_forwarded_for.split(',')[0]
    else:
        ip = request.META.get('REMOTE_ADDR')
    return ip


def validate_api_key(api_key):
    """
    Validate API key for external API access
    """
    if not api_key:
        return False

    # In production, store and validate API keys securely
    expected_api_key = getattr(settings, 'EXTERNAL_API_KEY', None)
    if not expected_api_key:
        return False

    return constant_time_compare(api_key, expected_api_key)


class SecurityAuditMiddleware:
    """
    Middleware to log security-relevant events
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)

        # Log security-relevant events
        if (response.status_code == 401 or
            response.status_code == 403 or
            response.status_code == 429):

            logger.info(
                f"Security event: {response.status_code} from {get_client_ip(request)} "
                f"for {request.method} {request.path}",
                extra={
                    'request': request,
                    'response': response,
                    'ip_address': get_client_ip(request),
                    'user_agent': request.META.get('HTTP_USER_AGENT', ''),
                    'status_code': response.status_code
                }
            )

        return response


# Security configuration for different environments
def get_security_settings():
    """
    Get security settings based on environment
    """
    if settings.DEBUG:
        # Development settings
        return {
            'SECURE_SSL_REDIRECT': False,
            'SECURE_HSTS_SECONDS': 0,
            'SECURE_HSTS_INCLUDE_SUBDOMAINS': False,
            'SECURE_HSTS_PRELOAD': False,
            'SESSION_COOKIE_SECURE': False,
            'CSRF_COOKIE_SECURE': False,
        }
    else:
        # Production settings
        return {
            'SECURE_SSL_REDIRECT': True,
            'SECURE_HSTS_SECONDS': 31536000,  # 1 year
            'SECURE_HSTS_INCLUDE_SUBDOMAINS': True,
            'SECURE_HSTS_PRELOAD': True,
            'SESSION_COOKIE_SECURE': True,
            'CSRF_COOKIE_SECURE': True,
            'SESSION_COOKIE_HTTPONLY': True,
            'CSRF_COOKIE_HTTPONLY': True,
            'X_FRAME_OPTIONS': 'DENY',
            'SECURE_CONTENT_TYPE_NOSNIFF': True,
            'SECURE_BROWSER_XSS_FILTER': True,
        }


# Utility functions for password security
def validate_password_strength(password):
    """
    Validate password strength
    """
    errors = []

    if len(password) < 8:
        errors.append("Password must be at least 8 characters long")

    if not re.search(r'[A-Z]', password):
        errors.append("Password must contain at least one uppercase letter")

    if not re.search(r'[a-z]', password):
        errors.append("Password must contain at least one lowercase letter")

    if not re.search(r'\d', password):
        errors.append("Password must contain at least one digit")

    if not re.search(r'[!@#$%^&*(),.?":{}|<>]', password):
        errors.append("Password must contain at least one special character")

    # Check for common patterns
    common_patterns = [
        r'123456', r'password', r'qwerty', r'abc123',
        r'letmein', r'admin', r'welcome'
    ]

    for pattern in common_patterns:
        if pattern.lower() in password.lower():
            errors.append(f"Password cannot contain common patterns like '{pattern}'")
            break

    return errors


def generate_device_fingerprint(request):
    """
    Generate a device fingerprint for additional security
    """
    ip = get_client_ip(request)
    user_agent = request.META.get('HTTP_USER_AGENT', '')

    # Add additional browser characteristics
    accept_language = request.META.get('HTTP_ACCEPT_LANGUAGE', '')
    accept_encoding = request.META.get('HTTP_ACCEPT_ENCODING', '')

    fingerprint_data = f"{ip}:{user_agent}:{accept_language}:{accept_encoding}"

    return hashlib.sha256(fingerprint_data.encode()).hexdigest()