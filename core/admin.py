from django.contrib import admin
from .models import SiteSettings, CoreValue, Service, TrustBenefit, ContactMessage, ChatSession, ChatMessage


@admin.register(SiteSettings)
class SiteSettingsAdmin(admin.ModelAdmin):
    list_display = ['site_name', 'email', 'phone']


@admin.register(CoreValue)
class CoreValueAdmin(admin.ModelAdmin):
    list_display = ['title', 'order']
    list_editable = ['order']


@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    list_display = ['title', 'order']
    list_editable = ['order']


@admin.register(TrustBenefit)
class TrustBenefitAdmin(admin.ModelAdmin):
    list_display = ['title', 'number', 'order']
    list_editable = ['order']


@admin.register(ContactMessage)
class ContactMessageAdmin(admin.ModelAdmin):
    list_display = ['name', 'email', 'subject', 'created_at', 'is_read']
    list_filter = ['is_read', 'created_at']
    search_fields = ['name', 'email', 'subject', 'message']

class ChatMessageInline(admin.TabularInline):
    model = ChatMessage
    readonly_fields = ['created_at']
    extra = 0

@admin.register(ChatSession)
class ChatSessionAdmin(admin.ModelAdmin):
    list_display = ['session_id', 'created_at', 'last_interaction']
    inlines = [ChatMessageInline]
    readonly_fields = ['session_id', 'created_at', 'last_interaction']
