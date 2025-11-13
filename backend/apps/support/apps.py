"""
Support app configuration for SurplusClaims Investment Platform
"""

from django.apps import AppConfig


class SupportConfig(AppConfig):
    """Django app configuration for Support app"""

    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.support'
    verbose_name = 'Support'

    def ready(self):
        """Initialize app when Django starts"""
        try:
            import apps.support.signals
        except ImportError:
            # Signals module is optional
            pass