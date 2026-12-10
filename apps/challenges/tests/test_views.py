from datetime import date, timedelta

import pytest
from django.urls import reverse

from apps.challenges.models import Challenge, ChallengeParticipant
from apps.habits.models import Habit


@pytest.mark.django_db
def test_user_can_join_challenge_with_valid_invite_code(client, user, second_user):
    today = date(2026, 12, 10)
    challenge = Challenge.objects.create(
        title="Утренний бег",
        creator=user,
        start_date=today,
        end_date=today + timedelta(days=7),
    )
    second_habit = Habit.objects.create(user=second_user, title="Пробежка 3 км")

    client.force_login(second_user)
    url = reverse("challenges:join")
    response = client.post(
        url,
        data={"invite_code": challenge.invite_code, "habit": second_habit.id},
    )

    assert response.status_code == 302
    assert ChallengeParticipant.objects.filter(
        challenge=challenge,
        user=second_user,
        habit=second_habit,
    ).exists()


@pytest.mark.django_db
def test_join_challenge_with_invalid_code_shows_error(client, second_user):
    second_habit = Habit.objects.create(user=second_user, title="Медитация")

    client.force_login(second_user)
    url = reverse("challenges:join")
    response = client.post(
        url,
        data={"invite_code": "WRONG999", "habit": second_habit.id},
    )

    assert response.status_code == 200
    assert "Челлендж с таким кодом не найден" in response.content.decode("utf-8")


@pytest.mark.django_db
def test_challenge_leaderboard_orders_by_score_descending(client, user, second_user):
    today = date(2026, 12, 10)
    challenge = Challenge.objects.create(
        title="Читаем каждый день",
        creator=user,
        start_date=today,
        end_date=today + timedelta(days=10),
    )
    ChallengeParticipant.objects.create(challenge=challenge, user=user, score=2)
    ChallengeParticipant.objects.create(challenge=challenge, user=second_user, score=5)

    client.force_login(user)
    url = reverse("challenges:detail", kwargs={"challenge_id": challenge.id})
    response = client.get(url)
    html = response.content.decode("utf-8")

    assert response.status_code == 200
    assert html.index("<td>maria</td>") < html.index("<td>alex</td>")