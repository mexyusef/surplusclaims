"""
Partner app configuration for SurplusClaims Investment Platform
"""

from django.apps import AppConfig


class PartnersConfig(AppConfig):
    """Django app configuration for Partners app"""

    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.partners'
    verbose_name = 'Partners'

    def ready(self):
        """Initialize app when Django starts"""
        try:
            import apps.partners.signals
        except ImportError:
            # Signals module is optional
            pass