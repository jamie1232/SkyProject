# AUTHOR:Jamie Buttigieg
from django.apps import AppConfig

# This class defines the configuration for the Schedule app, including the default auto field type and the name of the app.
class ScheduleConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'Schedule'