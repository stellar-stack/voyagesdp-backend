from datetime import timezone
from django.contrib.auth.models import AbstractUser
from django.db import models

class User(AbstractUser):

    GENDER_CHOICES = (
        ('MALE', 'Male'),
        ('FEMALE', 'Female'),
        ('OTHER', 'Other'),
    )

    gender = models.CharField(
        max_length=6,
        choices=GENDER_CHOICES,
        null=True,
        blank=True
    )

    dob = models.DateField(null=True, blank=True)
    country = models.CharField(max_length=50)

    profile_picture = models.ImageField(
        upload_to='profile_img/',
        null=True,
        blank=True
    )

    # FOLLOW SYSTEM (LinkedIn-style)
    followers = models.ManyToManyField(
        'self',
        symmetrical=False,
        related_name='following',
        blank=True
    )

    bio = models.TextField(max_length=500, blank=True)

    USER_ROLE = (
        ('USER', 'User'),
        ('ADMIN', 'Admin'),
    )

    role = models.CharField(
        max_length=6,
        choices=USER_ROLE,
        default='USER'
    )

    # ✅ NEW
    suspended_until = models.DateTimeField(null=True, blank=True)

    def is_suspended(self):
        return self.suspended_until and self.suspended_until > timezone.now()

    def __str__(self):
        return self.username
