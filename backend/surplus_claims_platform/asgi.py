"""
ASGI config for surplus_claims_platform project.
"""

import os

from django.core.asgi import get_asgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'surplus_claims_platform.settings')

application = get_asgi_application()