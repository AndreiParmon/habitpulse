import pytest

from apps.habits.models import Habit
from apps.users.models import User


@pytest.fixture
def user(db):
    return User.objects.create_user(
        username="alex",
        email="alex@example.com",
        password="strong-password-123",
    )


@pytest.fixture
def second_user(db):
    return User.objects.create_user(
        username="maria",
        email="maria@example.com",
        password="strong-password-123",
    )


@pytest.fixture
def habit(user):
    return Habit.objects.create(
        user=user,
        title="Читать 20 страниц",
        frequency=Habit.Frequency.DAILY,
    )