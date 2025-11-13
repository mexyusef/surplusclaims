"""
Analytics app configuration for SurplusClaims Investment Platform
"""

from django.apps import AppConfig


class AnalyticsConfig(AppConfig):
    """Django app configuration for Analytics app"""

    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.analytics'
    verbose_name = 'Analytics'

    def ready(self):
        """Initialize app when Django starts"""
        try:
            import apps.analytics.signals
        except ImportError:
            # Signals module is optional
            pass