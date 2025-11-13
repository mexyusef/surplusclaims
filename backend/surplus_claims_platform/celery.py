import os
from celery import Celery

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'surplus_claims_platform.settings')

app = Celery('surplus_claims_platform')
app.config_from_object('django.conf:settings', namespace='CELERY')
app.autodiscover_tasks()