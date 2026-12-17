from datetime import timedelta
from django.utils import timezone
from .models import ActivityLog, SecurityAlert

from django.contrib.auth.signals import (
    user_logged_in,
    user_login_failed,
    user_logged_out,
)
from django.dispatch import receiver
from .models import ActivityLog


def get_client_ip(request):
    if request:
        return request.META.get('REMOTE_ADDR')
    return None


# Successful login
@receiver(user_logged_in)
def log_successful_login(sender, request, user, **kwargs):
    ActivityLog.objects.create(
        user=user,
        activity_type='login',
        description='User logged in successfully',
        ip_address=get_client_ip(request)
    )


# Failed login
@receiver(user_login_failed)
def log_failed_login(sender, credentials, request, **kwargs):
    username = credentials.get('username') or credentials.get('email') or 'Unknown'

    ip = get_client_ip(request)

    # Save failed login activity
    ActivityLog.objects.create(
        user=None,
        activity_type='failed_login',
        description=f'Failed login attempt for username: {username}',
        ip_address=ip
    )

    # Skip detection if IP is unavailable
    if not ip:
        return

    # Check failed attempts within the last 10 minutes
    time_limit = timezone.now() - timedelta(minutes=10)

    attempts = ActivityLog.objects.filter(
        activity_type='failed_login',
        ip_address=ip,
        timestamp__gte=time_limit
    ).count()

    # Trigger alert after 5 failed attempts
    if attempts >= 5:
        alert, created = SecurityAlert.objects.get_or_create(
            ip_address=ip,
            is_resolved=False,
            defaults={
                'description': 'Multiple failed login attempts detected from this IP.',
                'attempt_count': attempts
            }
        )

        if not created:
            alert.attempt_count = attempts
            alert.description = (
                'Multiple failed login attempts detected from this IP.'
            )
            alert.save()


# Successful logout
@receiver(user_logged_out)
def log_successful_logout(sender, request, user, **kwargs):
    ActivityLog.objects.create(
        user=user,
        activity_type='logout',
        description='User logged out successfully',
        ip_address=get_client_ip(request)
    )
