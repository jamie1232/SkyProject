# AUTHOR:Jack Connolly
from django.contrib import admin
from .models import Meeting

@admin.register(Meeting)
class MeetingAdmin(admin.ModelAdmin):
    list_display = ('team', 'platform', 'date', 'time', 'recurrence', 'created_at')
    list_filter = ('platform', 'recurrence', 'team', 'date')
    search_fields = ('message', 'team__teamName')
    fieldsets = (
        ('Basic Information', {
            'fields': ('team', 'platform', 'message')}),
        ('Schedule', {
            'fields': ('date', 'time')}),
        ('Recurrence Settings', {
            'fields': ('recurrence', 'end_condition', 'occurrences', 'recurrence_end_date')}),
        ('Metadata', {
            'fields': ('created_at',),'classes': ('collapse',)}),
    )
    readonly_fields = ('created_at',)