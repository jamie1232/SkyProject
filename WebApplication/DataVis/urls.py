# AUTHOR:Jamie Buttigieg
from django.urls import path # Import the path function to define URL patterns
from .views import datavisualisation # Import the datavisualisation view from the current app's views module

urlpatterns = [ 
    path('data-visualisation/', datavisualisation, name='datavisualisation'), 
] # Define the URL pattern for the data visualisation page, mapping it to the datavisualisation 
  # view and giving it a name for easy reference in templates and other parts of the application.