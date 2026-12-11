from django.urls import path

from . import views
from .views import challenge_detail_view, challenge_list_view, join_challenge_view

app_name = "challenges"

urlpatterns = [
    path("", challenge_list_view, name="list"),
    path("join/", join_challenge_view, name="join"),
    path("<int:challenge_id>/", challenge_detail_view, name="detail"),
    path("challenges/<int:pk>/delete/", views.delete_challenge_view, name="challenge_delete"),
    path("<int:pk>/delete/", views.delete_challenge_view, name="delete"),
    path("participations/<int:pk>/leave/", views.leave_challenge_view, name="leave"),
]
