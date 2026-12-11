from django import forms

from .models import Habit


class HabitForm(forms.ModelForm):
    class Meta:
        model = Habit
        fields = ["title", "description", "frequency", "is_active"]
        widgets = {
            "title": forms.TextInput(attrs={
                "placeholder": "Например, выпить стакан воды",
                "autocomplete": "off",
            }),
            "description": forms.Textarea(attrs={
                "rows": 2,
                "placeholder": "Короткая заметка или цель (необязательно)",
            }),
            "frequency": forms.Select(),
        }