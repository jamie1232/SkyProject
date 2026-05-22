#  Author : Musa Syfullah Hamzah

from django.urls import path
from . import views

urlpatterns = [
    path('dashboard/', views.dashboardhome, name='dashboard'),
    path('logout/', views.logout_view, name='logout'),
]