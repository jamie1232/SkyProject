#AUTHOR: Jack Connolly
from django.contrib import admin
from .models import Team

@admin.register(Team)
class TeamAdmin(admin.ModelAdmin):
    list_display = ('teamName', 'departmentID', 'managerID', 'status')
    list_filter = ('status', 'departmentID')
    search_fields = ('teamName', 'contactEmail')