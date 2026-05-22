#AUTHOR: Jack Connolly
from django.apps import AppConfig

class AuditConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'Audit'

    def ready(self):
        import Audit.signals #enable signals.py to listen for changes