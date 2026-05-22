# AUTHOR:Jamie Buttigieg
from django.urls import path
from .views import schedule_index

urlpatterns = [
    path('schedule/', schedule_index, name='schedule'),
] # Define the URL pattern for the schedule page, mapping it to the schedule_index 
  # view and giving it a name for easy reference in templates and other parts of the application.