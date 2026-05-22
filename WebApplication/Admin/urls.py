#AUTHOR:Jack Connolly

from django.urls import path
from . import views

urlpatterns = [
    path('add_teams/', views.add_teams, name='add_teams'), #render add teams page
    path('teams_management/', views.teams_management, name='teams_management'), #render teams management page
    path('user_permissions/', views.user_permissions, name='user_permissions'), #render user permissions page
    path('edit-team/<int:teamID>/', views.edit_team, name='edit_team'), #render edit teams page with a teamID
]