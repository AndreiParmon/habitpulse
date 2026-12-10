from datetime import date, timedelta

import pytest

from apps.challenges.models import Challenge, ChallengeParticipant
from apps.habits.models import HabitLog
from apps.habits.services import toggle_habit_today


@pytest.mark.django_db
def test_toggle_habit_completes_and_uncompletes(habit):
    today = date(2026, 12, 10)

    # Первый клик: привычка выполнена, серия = 1
    completed = toggle_habit_today(habit, target_date=today)
    habit.refresh_from_db()

    assert completed is True
    assert habit.current_streak == 1
    assert habit.best_streak == 1
    assert HabitLog.objects.filter(habit=habit, date=today).exists()

    # Второй клик в тот же день: отметка снята, серия = 0
    completed_again = toggle_habit_today(habit, target_date=today)
    habit.refresh_from_db()

    assert completed_again is False
    assert habit.current_streak == 0
    assert not HabitLog.objects.filter(habit=habit, date=today).exists()


@pytest.mark.django_db
def test_streak_increments_on_consecutive_days(habit):
    day_1 = date(2026, 12, 8)
    day_2 = date(2026, 12, 9)
    day_3 = date(2026, 12, 10)

    toggle_habit_today(habit, target_date=day_1)
    toggle_habit_today(habit, target_date=day_2)
    toggle_habit_today(habit, target_date=day_3)
    habit.refresh_from_db()

    assert habit.current_streak == 3
    assert habit.best_streak == 3


@pytest.mark.django_db
def test_streak_resets_after_missed_day(habit):
    day_1 = date(2026, 12, 7)
    day_3 = date(2026, 12, 9)  # 8 декабря пропущено

    toggle_habit_today(habit, target_date=day_1)
    toggle_habit_today(habit, target_date=day_3)
    habit.refresh_from_db()

    assert habit.current_streak == 1
    assert habit.best_streak == 1


@pytest.mark.django_db
def test_toggle_updates_active_challenge_score(user, habit):
    today = date(2026, 12, 10)
    challenge = Challenge.objects.create(
        title="Декабрьский рывок",
        creator=user,
        start_date=today - timedelta(days=1),
        end_date=today + timedelta(days=5),
    )
    participant = ChallengeParticipant.objects.create(
        challenge=challenge,
        user=user,
        habit=habit,
    )

    toggle_habit_today(habit, target_date=today)
    participant.refresh_from_db()
    assert participant.score == 1

    toggle_habit_today(habit, target_date=today)
    participant.refresh_from_db()
    assert participant.score == 0