from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    email = models.EmailField("Email", unique=True)
    avatar = models.ImageField("Аватар", upload_to="avatars/", blank=True, null=True)
    timezone = models.CharField("Часовой пояс", max_length=50, default="UTC")

    def __str__(self) -> str:
        return self.username