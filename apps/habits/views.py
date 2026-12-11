from datetime import date

from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import HabitForm
from .models import Habit, HabitLog
from .services import toggle_habit_today


@login_required
def dashboard_view(request):
    today = date.today()
    if request.method == "POST":
        form = HabitForm(request.POST)
        if form.is_valid():
            habit = form.save(commit=False)
            habit.user = request.user
            habit.save()
            return redirect("habits:dashboard")
    else:
        form = HabitForm()

    habits = Habit.objects.filter(user=request.user, is_active=True)
    completed_ids = set(
        HabitLog.objects.filter(habit__in=habits, date=today).values_list("habit_id", flat=True)
    )

    return render(
        request,
        "habits/dashboard.html",
        {
            "habits": habits,
            "completed_ids": completed_ids,
            "form": form,
            "today": today,
        },
    )


@login_required
@require_POST
def toggle_habit_view(request, habit_id: int):
    habit = get_object_or_404(Habit, id=habit_id, user=request.user)
    completed = toggle_habit_today(habit)
    return render(
        request,
        "habits/_habit_card.html",
        {"habit": habit, "is_completed": completed},
    )


@login_required
@require_POST
def delete_habit_view(request, pk: int):
    habit = get_object_or_404(Habit, pk=pk, user=request.user)
    habit.delete()
    return redirect("habits:dashboard")