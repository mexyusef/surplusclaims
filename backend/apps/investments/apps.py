"""
Investment app configuration for SurplusClaims Investment Platform
"""

from django.apps import AppConfig


class InvestmentsConfig(AppConfig):
    """Django app configuration for Investments app"""

    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.investments'
    verbose_name = 'Investments'

    def ready(self):
        """Initialize app when Django starts"""
        try:
            import apps.investments.signals
        except ImportError:
            # Signals module is optional
            pass