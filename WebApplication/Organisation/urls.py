from django.urls import path
from . import views

urlpatterns = [
    path('organisation/', views.organisation_index, name='organisation'),
    path('departments/', views.departments_index, name='departments'),
    path('departments/<int:pk>/', views.department_detail, name='department_detail'),
]