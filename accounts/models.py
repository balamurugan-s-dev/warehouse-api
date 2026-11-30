from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    ROLE_ADMIN = "admin"
    ROLE_AUDITOR = "auditor"
    ROLE_TECHNICIAN = "technician"

    ROLE_CHOICES = [
        (ROLE_ADMIN, "Admin"),
        (ROLE_AUDITOR, "Auditor"),
        (ROLE_TECHNICIAN, "Technician"),
    ]

    role = models.CharField(
        max_length=20,
        choices=ROLE_CHOICES,
        default=ROLE_TECHNICIAN,
    )

    class Meta:
        ordering = ["id"]

    def __str__(self):
        return f"{self.username} ({self.get_role_display()})"
