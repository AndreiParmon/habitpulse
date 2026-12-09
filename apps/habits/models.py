from django.conf import settings
from django.db import models


class Habit(models.Model):
    class Frequency(models.TextChoices):
        DAILY = "daily", "Ежедневно"
        WEEKLY = "weekly", "По дням недели"

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="habits",
        verbose_name="Пользователь",
    )
    title = models.CharField("Название", max_length=120)
    description = models.TextField("Описание", blank=True)
    frequency = models.CharField(
        "Периодичность",
        max_length=10,
        choices=Frequency.choices,
        default=Frequency.DAILY,
    )
    # Например: [0, 2, 4] для Пн, Ср, Пт (пустой список для DAILY)
    target_days = models.JSONField("Целевые дни недели", default=list, blank=True)
    current_streak = models.PositiveIntegerField("Текущая серия", default=0)
    best_streak = models.PositiveIntegerField("Лучшая серия", default=0)
    is_active = models.BooleanField("Активна", default=True)
    created_at = models.DateTimeField("Создана", auto_now_add=True)

    class Meta:
        verbose_name = "Привычка"
        verbose_name_plural = "Привычки"
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"{self.title} ({self.user.username})"


class HabitLog(models.Model):
    habit = models.ForeignKey(
        Habit,
        on_delete=models.CASCADE,
        related_name="logs",
        verbose_name="Привычка",
    )
    date = models.DateField("Дата выполнения")
    note = models.CharField("Заметка", max_length=255, blank=True)
    created_at = models.DateTimeField("Время отметки", auto_now_add=True)

    class Meta:
        verbose_name = "Отметка привычки"
        verbose_name_plural = "Отметки привычек"
        ordering = ["-date"]
        constraints = [
            models.UniqueConstraint(
                fields=["habit", "date"],
                name="unique_habit_log_per_date",
            )
        ]

    def __str__(self) -> str:
        return f"{self.habit.title} — {self.date}"