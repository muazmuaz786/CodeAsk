from django.db import models
from django.contrib.auth.models import AbstractUser


class User(AbstractUser):
    role_choices = [
        ("admin", "Admin"),
        ("user", "User"),
    ]

    role = models.CharField(max_length=20, choices=role_choices, default="user")
    full_name = models.CharField(max_length=255, blank=True)
    date_of_birth = models.DateField(blank=True, null=True)
    profile_picture = models.ImageField(
        upload_to='profile_pictures/', null=True, blank=True
    )
