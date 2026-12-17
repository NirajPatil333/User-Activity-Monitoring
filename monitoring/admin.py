
from django.contrib import admin
from .models import ActivityLog, SecurityAlert

@admin.register(ActivityLog)
class ActivityLogAdmin(admin.ModelAdmin):

    list_display = (
        'activity_type',
        'user',
        'ip_address',
        'timestamp',
    )

    list_filter = (
        'activity_type',
        'timestamp',
    )

    search_fields = (
        'activity_type',
        'description',
        'user__username',
        'ip_address',
    )

    ordering = ('-timestamp',)

@admin.register(SecurityAlert)
class SecurityAlertAdmin(admin.ModelAdmin):

    list_display = (
        'ip_address',
        'attempt_count',
        'created_at',
        'is_resolved',
    )

    list_filter = ('is_resolved', 'created_at')
    search_fields = ('ip_address', 'description')