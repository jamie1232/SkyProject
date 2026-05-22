#AUTHOR:Jamie Buttigieg, Jack Connolly, Musa Hamzah, Sarwar Jahedi

from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('Home.urls')),
    path('', include('Dashboard.urls')),
    path('', include('Schedule.urls')),
    path('', include('Teams.urls')),
    path('messages/', include('Message.urls')),
    path('', include('Admin.urls')),
    path('', include('DataVis.urls')),
    path('', include('Organisation.urls')),
    path('', include('Profile.urls')),
    path('', include('Reports.urls')),
]
