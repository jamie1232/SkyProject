from django.urls import path
from . import views

urlpatterns = [
    path('reports/', views.reports_index, name='reports'),
    path('reports/export/pdf/', views.export_reports_pdf, name='reports_pdf'),
    path('reports/export/excel/', views.export_reports_excel, name='reports_excel'),
]
