
from django.shortcuts import render
from django.contrib.auth.models import User
from .models import ActivityLog, SecurityAlert
from django.db.models import Count
from django.contrib.auth.decorators import login_required
import csv 
from django.http import HttpResponse

from django.contrib.sessions.models import Session
from django.utils import timezone
from django.contrib.auth.decorators import user_passes_test

@login_required
def dashboard(request):
    ip_address = request.META.get('REMOTE_ADDR')

    ActivityLog.objects.create(
        user=request.user,
        activity_type='dashboard_view',
        description='User viewed the dashboard',
        ip_address=ip_address
    )

    total_users = User.objects.count()

    total_activities = ActivityLog.objects.count()

    failed_logins = ActivityLog.objects.filter(
        activity_type='failed_login'
    ).count()

    unresolved_alerts = SecurityAlert.objects.filter(
        is_resolved=False
    ).count()



    security_alerts = SecurityAlert.objects.order_by('-created_at')[:10]

    activity_chart_data = list(
    ActivityLog.objects.values('activity_type')
    .annotate(total=Count('id'))
    )


    # Activity filters
    activity_type = request.GET.get('activity_type', '')
    activity_date = request.GET.get('activity_date', '')

    recent_activities = ActivityLog.objects.order_by('-timestamp')

    if activity_type in ['login', 'logout', 'failed_login']:
        recent_activities = recent_activities.filter(
            activity_type=activity_type
        )

    if activity_date:
        recent_activities = recent_activities.filter(
            timestamp__date=activity_date
        )

    recent_activities = recent_activities[:10]

    context = {
        'total_users': total_users,
        'total_activities': total_activities,
        'failed_logins': failed_logins,
        'unresolved_alerts': unresolved_alerts,
        'recent_activities': recent_activities,
        'security_alerts': security_alerts,
        'activity_chart_data': activity_chart_data,
        'selected_activity_type': activity_type,
        'selected_activity_date': activity_date,
    }


    return render(request, 'monitoring/dashboard.html', context)


@login_required
def audit_report(request):

    activities = ActivityLog.objects.select_related(
        'user'
    ).order_by('-timestamp')

    context = {
        'activities': activities,
    }

    return render(
        request,
        'monitoring/audit_report.html',
        context
    )

@login_required
def export_activity_csv(request):

    activities = ActivityLog.objects.select_related(
        'user'
    ).order_by('-timestamp')

    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = (
        'attachment; filename="activity_report.csv"'
    )

    writer = csv.writer(response)

    writer.writerow([
        'User',
        'Activity Type',
        'Description',
        'IP Address',
        'Timestamp'
    ])

    for activity in activities:
        writer.writerow([
            activity.user.username if activity.user else 'Unknown',
            activity.activity_type,
            activity.description,
            activity.ip_address or 'N/A',
            activity.timestamp.strftime('%d-%m-%Y %H:%M:%S')
        ])

    return response

@user_passes_test(lambda user: user.is_staff)
def session_management(request):

    active_sessions = Session.objects.filter(
        expire_date__gt=timezone.now()
    )

    session_data = []

    for session in active_sessions:
        data = session.get_decoded()
        user_id = data.get('_auth_user_id')

        if user_id:
            try:
                user = User.objects.get(id=user_id)

                session_data.append({
                
                    'username': user.username,
                    'expire_date': session.expire_date,
                })

            except User.DoesNotExist:
                continue

    context = {
        'active_sessions': session_data,
    }

    return render(
        request,
        'monitoring/session_management.html',
        context
    )