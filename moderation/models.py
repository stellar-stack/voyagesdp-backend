from django.db import models
from api.models import User
from posts.models import Post
from communities.models import Community

class Moderator(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    communities = models.ManyToManyField(
        Community,
        blank=True,
        related_name='moderators_link'  # unique to avoid clash
    )

    def pending_reports(self):
        from .models import Report
        return Report.objects.filter(
            post__community__in=self.communities.all(),
            status='PENDING'
        )

    def __str__(self):
        return f"Moderator: {self.user.username}"


class Report(models.Model):
    post = models.ForeignKey(
        Post, 
        on_delete=models.CASCADE, 
        related_name='reports'  # post.reports.all()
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

    def __str__(self):
        return f"Report on {self.post.id} by {self.reported_by.username} - {self.status}"


# moderation/models.py (or a separate notifications app if preferred)
class Notification(models.Model):
    NOTIF_TYPE = (
        ('REPORT_USER', 'Post Reported'),     # For user whose post is reported
        ('REPORT_MODERATOR', 'New Report'),   # For moderators
    )

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='notifications')
    post = models.ForeignKey(Post, on_delete=models.CASCADE, null=True, blank=True)
    notif_type = models.CharField(max_length=20, choices=NOTIF_TYPE)
    message = models.TextField()
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Notification for {self.user.username} - {self.notif_type}"
