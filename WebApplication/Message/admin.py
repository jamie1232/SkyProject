#  Author : Musa Syfullah Hamzah

from django.contrib import admin
from .models import Message


@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'sender',
        'recipient',
        'subject',
        'is_draft',
        'is_read',
        'sent_at',
        'updated_at',
    )
    list_filter = ('is_draft', 'is_read', 'sent_at', 'updated_at')
    search_fields = (
        'subject',
        'body',
        'sender__username',
        'recipient__username',
    )