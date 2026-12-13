from datetime import date, timedelta

from django.db import transaction
from django.db.models import F

from apps.challenges.models import ChallengeParticipant

from .models import Habit, HabitLog


def calculate_streaks(habit: Habit, today: date) -> tuple[int, int]:
    """Пересчитывает текущую и лучшую серию непрерывных дней для привычки."""
    dates = list(habit.logs.order_by("-date").values_list("date", flat=True))
    if not dates:
        return 0, 0

    # Текущая серия актуальна, если отметка есть за сегодня или вчера
    current_streak = 0
    if dates[0] in (today, today - timedelta(days=1)):
        expected_date = dates[0]
        for log_date in dates:
            if log_date == expected_date:
                current_streak += 1
                expected_date -= timedelta(days=1)
            else:
                break

    # Лучшая серия за всю историю по оставшимся датам (dates отсортированы по убыванию)
    best_streak = 0
    run_streak = 1
    for i in range(1, len(dates)):
        if dates[i - 1] - dates[i] == timedelta(days=1):
            run_streak += 1
        else:
            best_streak = max(best_streak, run_streak)
            run_streak = 1
    best_streak = max(best_streak, run_streak, current_streak)

    return current_streak, best_streak


@transaction.atomic
def toggle_habit_today(habit: Habit, target_date: date | None = None) -> bool:
    """
    Переключает выполнение привычки за дату.
    Возвращает True, если привычка отмечена выполненной, и False, если отметка снята.
    """
    today = target_date or date.today()
    log, created = HabitLog.objects.get_or_create(habit=habit, date=today)

    if created:
        completed = True
        score_delta = 1
    else:
        log.delete()
        completed = False
        score_delta = -1

    current_streak, best_streak = calculate_streaks(habit, today)
    habit.current_streak = current_streak
    habit.best_streak = best_streak
    habit.save(update_fields=["current_streak", "best_streak"])

    # Обновляем очки во всех активных челленджах, привязанных к этой привычке
    participants = ChallengeParticipant.objects.filter(
        habit=habit,
        status=ChallengeParticipant.Status.ACTIVE,
        challenge__start_date__lte=today,
        challenge__end_date__gte=today,
    )
    if score_delta > 0:
        participants.update(score=F("score") + 1)
    else:
        participants.filter(score__gt=0).update(score=F("score") - 1)

    return completed
