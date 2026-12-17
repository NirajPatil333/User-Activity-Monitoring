from django.db import models


class ActivityLog(models.Model):
    activity_type = models.CharField(max_length=100)
    description = models.TextField()
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    timestamp = models.DateTimeField(auto_now_add=True)

    user = models.ForeignKey(
    'auth.User',
    on_delete=models.CASCADE,
    related_name='activity_logs',
    null=True,
    blank=True
)

    def __str__(self):
       return self.activity_type



class SecurityAlert(models.Model):
    ip_address = models.GenericIPAddressField()
    description = models.TextField()
    attempt_count = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    is_resolved = models.BooleanField(default=False)

    def __str__(self):
        return f"Security Alert - {self.ip_address}"
