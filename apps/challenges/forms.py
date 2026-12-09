from django import forms

from apps.habits.models import Habit

from .models import Challenge


class ChallengeForm(forms.ModelForm):
    class Meta:
        model = Challenge
        fields = ("title", "description", "start_date", "end_date")
        widgets = {
            "start_date": forms.DateInput(attrs={"type": "date"}),
            "end_date": forms.DateInput(attrs={"type": "date"}),
        }


class JoinChallengeForm(forms.Form):
    invite_code = forms.CharField(label="Код приглашения", max_length=16)
    habit = forms.ModelChoiceField(label="Привязать привычку", queryset=Habit.objects.none())

    def __init__(self, user, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["habit"].queryset = Habit.objects.filter(user=user, is_active=True)