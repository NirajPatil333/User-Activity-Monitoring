
from django.shortcuts import render
from django.contrib.auth.models import User
from .models import ActivityLog, SecurityAlert
from django.db.models import Count
from django.contrib.auth.decorators import login_required


@login_required
def dashboard(request):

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
