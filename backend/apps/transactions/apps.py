"""
Transaction app configuration for SurplusClaims Investment Platform
"""

from django.apps import AppConfig


class TransactionsConfig(AppConfig):
    """Django app configuration for Transactions app"""

    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.transactions'
    verbose_name = 'Transactions'

    def ready(self):
        """Initialize app when Django starts"""
        try:
            import apps.transactions.signals
        except ImportError:
            # Signals module is optional
            pass