from django.contrib import admin

from .models import Habit, HabitLog


@admin.register(Habit)
class HabitAdmin(admin.ModelAdmin):
    list_display = ("title", "user", "frequency", "current_streak", "best_streak", "is_active")
    list_filter = ("frequency", "is_active")
    search_fields = ("title", "user__username")


@admin.register(HabitLog)
class HabitLogAdmin(admin.ModelAdmin):
    list_display = ("habit", "date", "note", "created_at")
    list_filter = ("date",)
    search_fields = ("habit__title", "note")