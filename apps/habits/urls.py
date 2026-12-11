from django.urls import path

from .views import dashboard_view, delete_habit_view, toggle_habit_view

app_name = "habits"

urlpatterns = [
    path("", dashboard_view, name="dashboard"),
    path("<int:habit_id>/toggle/", toggle_habit_view, name="toggle"),
    path("habits/<int:pk>/delete/", delete_habit_view, name="habit_delete"),
]