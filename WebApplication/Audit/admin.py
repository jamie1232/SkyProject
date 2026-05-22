#AUTHOR: Jack Connolly
from django.contrib import admin
from .models import Audit

@admin.register(Audit)
class AuditAdmin(admin.ModelAdmin):
    list_display = ('auditID', 'entityType', 'entityID', 'actionID', 'lastEditDate', 'changedBy')
    list_filter = ('entityType', 'actionID', 'changedBy')
    search_fields = ('entityID', 'changedBy')
    readonly_fields = ('auditID', 'entityType', 'entityID', 'actionID', 'lastEditDate', 'changedBy')
