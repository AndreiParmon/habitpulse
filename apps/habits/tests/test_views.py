import pytest
from django.urls import reverse


@pytest.mark.django_db
def test_dashboard_redirects_anonymous_user(client):
    url = reverse("habits:dashboard")
    response = client.get(url)

    assert response.status_code == 302
    assert "/accounts/login/" in response.url


@pytest.mark.django_db
def test_authenticated_user_can_toggle_own_habit_via_htmx(client, user, habit):
    client.force_login(user)
    url = reverse("habits:toggle", kwargs={"habit_id": habit.id})

    response = client.post(url, HTTP_HX_REQUEST="true")
    habit.refresh_from_db()

    assert response.status_code == 200
    assert habit.current_streak == 1
    assert "Выполнено ✓" in response.content.decode("utf-8")


@pytest.mark.django_db
def test_user_cannot_toggle_another_users_habit(client, second_user, habit):
    client.force_login(second_user)
    url = reverse("habits:toggle", kwargs={"habit_id": habit.id})

    response = client.post(url)
    habit.refresh_from_db()

    assert response.status_code == 404
    assert habit.current_streak == 0