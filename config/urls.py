
from django.contrib import admin
from django.urls import path
from django.contrib.auth import views as auth_views
from monitoring import views

urlpatterns = [
    path('admin/', admin.site.urls),

    path('', views.dashboard, name='dashboard'),

    path(
        'login/',
        auth_views.LoginView.as_view(
            template_name='registration/login.html',
            redirect_authenticated_user=True
        ),
        name='login'
    ),

    path(
        'logout/',
        auth_views.LogoutView.as_view(next_page='login'),
        name='logout'
    ),

    path('audit-report/', views.audit_report, name='audit_report'),

    path(
    'export-activity-csv/',
    views.export_activity_csv,
    name='export_activity_csv'
    ),

    path(
    'session-management/',
    views.session_management,
    name='session_management'
    ),
]
