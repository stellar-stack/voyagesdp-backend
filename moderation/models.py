# moderation/models.py
from django.db import models
from api.models import User
from posts.models import Post


# moderation/models.py

class Report(models.Model):
    post = models.ForeignKey(
        Post,
        on_delete=models.CASCADE,
        related_name='reports'
    )
    reported_by = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='reports_made'
    )
    reported_user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='reports_received'
    )
    reason = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    STATUS = (
        ('PENDING', 'Pending'),
        ('RESOLVED', 'Resolved'),
    )
    status = models.CharField(max_length=10, choices=STATUS, default='PENDING')

    class Meta:
        unique_together = ('post', 'reported_by')  # ✅ KEY LINE



class Notification(models.Model):
    NOTIF_TYPE = (
        ('REPORT_USER', 'Post Reported'),
        ('REPORT_ADMIN', 'New Report'),
    )

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='notifications'
    )
    post = models.ForeignKey(
        Post,
        on_delete=models.CASCADE,
        null=True,
        blank=True
    )
    notif_type = models.CharField(max_length=20, choices=NOTIF_TYPE)
    message = models.TextField()
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Notification for {self.user.username}"
