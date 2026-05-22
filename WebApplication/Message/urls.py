#  Author : Musa Syfullah Hamzah

from django.urls import path
from . import views

app_name = 'messaging'

urlpatterns = [
    path('', views.inbox, name='inbox'),
    path('compose/', views.compose_message, name='compose'),
    path('sent/', views.sent_messages, name='sent'),
    path('drafts/', views.drafts, name='drafts'),
    path('draft/<int:pk>/edit/', views.compose_message, name='edit_draft'),
    path('draft/<int:pk>/delete/', views.delete_draft, name='delete_draft'),
    path('logout/', views.logout_user, name='logout'),
    path('<int:pk>/', views.message_detail, name='detail'),
]