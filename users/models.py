from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    # three roles as described in the brief
    VIEWER = 'viewer'
    ANALYST = 'analyst'
    ADMIN = 'admin'

    ROLE_CHOICES = [
        (VIEWER, 'Viewer'),
        (ANALYST, 'Analyst'),
        (ADMIN, 'Admin'),
    ]

    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default=VIEWER)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.username} ({self.role})"

    # convenience helpers so views stay readable
    @property
    def is_admin_user(self):
        return self.role == self.ADMIN

    @property
    def is_analyst(self):
        return self.role in (self.ANALYST, self.ADMIN)
