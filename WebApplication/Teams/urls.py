#AUTHOR:Jack Connolly

from django.urls import path
from . import views

urlpatterns = [
    path('teams/', views.teams_index, name='teams'), #render teams page
]