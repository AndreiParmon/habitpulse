from django.contrib import admin

from .models import Challenge, ChallengeParticipant


@admin.register(Challenge)
class ChallengeAdmin(admin.ModelAdmin):
    list_display = ("title", "creator", "start_date", "end_date", "invite_code")
    search_fields = ("title", "invite_code")


@admin.register(ChallengeParticipant)
class ChallengeParticipantAdmin(admin.ModelAdmin):
    list_display = ("user", "challenge", "habit", "score", "status")
    list_filter = ("status",)
    search_fields = ("user__username", "challenge__title")