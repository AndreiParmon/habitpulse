import secrets

from django.conf import settings
from django.db import models

from apps.habits.models import Habit


def generate_invite_code() -> str:
    return secrets.token_urlsafe(6)


class Challenge(models.Model):
    creator = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="created_challenges",
        verbose_name="Создатель",
    )
    title = models.CharField("Название челленджа", max_length=120)
    description = models.TextField("Описание", blank=True)
    start_date = models.DateField("Дата старта")
    end_date = models.DateField("Дата окончания")
    invite_code = models.CharField(
        "Код приглашения",
        max_length=16,
        unique=True,
        default=generate_invite_code,
    )
    created_at = models.DateTimeField("Создан", auto_now_add=True)

    class Meta:
        verbose_name = "Челлендж"
        verbose_name_plural = "Челленджи"
        ordering = ["-start_date"]

    def __str__(self) -> str:
        return self.title


class ChallengeParticipant(models.Model):
    class Status(models.TextChoices):
        ACTIVE = "active", "Участвует"
        COMPLETED = "completed", "Завершил"
        DROPPED = "dropped", "Выбыл"

    challenge = models.ForeignKey(
        Challenge,
        on_delete=models.CASCADE,
        related_name="participants",
        verbose_name="Челлендж",
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="challenge_participations",
        verbose_name="Участник",
    )
    habit = models.ForeignKey(
        Habit,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="challenge_links",
        verbose_name="Привязанная привычка",
    )
    score = models.PositiveIntegerField("Очки", default=0)
    status = models.CharField(
        "Статус",
        max_length=12,
        choices=Status.choices,
        default=Status.ACTIVE,
    )
    joined_at = models.DateTimeField("Присоединился", auto_now_add=True)

    class Meta:
        verbose_name = "Участник челленджа"
        verbose_name_plural = "Участники челленджей"
        ordering = ["-score", "joined_at"]
        constraints = [
            models.UniqueConstraint(
                fields=["challenge", "user"],
                name="unique_user_per_challenge",
            )
        ]

    def __str__(self) -> str:
        return f"{self.user.username} в «{self.challenge.title}»"