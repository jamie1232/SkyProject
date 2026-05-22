#AUTHOR:Jack Connolly

from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='home_index'), #render home page
    path('help/', views.help_page, name='help'), #render help page
    path('contact/', views.contact_page, name='contact'), #render contact page
    path('signup/', views.signup_page, name='signup'), #render signup page
    path('login/', views.UserLoginView.as_view(), name='login'), #render login page
    path("forgot_password/", views.forgot_password, name='forgot_password'), #render forgot password page
    path("reset-password/<int:user_id>/", views.reset_password, name='reset_password') #render reset password page with user id
]