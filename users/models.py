# users/models.py
from django.contrib.auth.models import AbstractUser
from django.db import models

class User(AbstractUser):
    phone = models.CharField("Phone number", max_length=20, blank=True, null=True)

    def __str__(self):
        return self.username
