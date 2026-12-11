from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import ChallengeForm, JoinChallengeForm
from .models import Challenge, ChallengeParticipant


@login_required
def challenge_list_view(request):
    if request.method == "POST":
        form = ChallengeForm(request.POST)
        if form.is_valid():
            challenge = form.save(commit=False)
            challenge.creator = request.user
            challenge.save()
            return redirect("challenges:detail", challenge_id=challenge.id)
    else:
        form = ChallengeForm()

    participations = ChallengeParticipant.objects.filter(user=request.user).select_related(
        "challenge"
    )
    created = Challenge.objects.filter(creator=request.user)
    created_challenges = Challenge.objects.filter(creator=request.user).order_by("-created_at")
    return render(
        request,
        "challenges/list.html",
        {
            "participations": participations,
            "created": created,
            "created_challenges": created_challenges,
            "form": form,
        },
    )


@login_required
def challenge_detail_view(request, challenge_id: int):
    challenge = get_object_or_404(Challenge, id=challenge_id)
    leaderboard = challenge.participants.select_related("user", "habit").order_by(
        "-score", "joined_at"
    )
    return render(
        request,
        "challenges/detail.html",
        {"challenge": challenge, "leaderboard": leaderboard},
    )


@login_required
def join_challenge_view(request):
    error = None
    if request.method == "POST":
        form = JoinChallengeForm(request.user, request.POST)
        if form.is_valid():
            code = form.cleaned_data["invite_code"].strip()
            challenge = Challenge.objects.filter(invite_code=code).first()
            if not challenge:
                error = "Челлендж с таким кодом не найден."
            else:
                ChallengeParticipant.objects.get_or_create(
                    challenge=challenge,
                    user=request.user,
                    defaults={"habit": form.cleaned_data["habit"]},
                )
                return redirect("challenges:detail", challenge_id=challenge.id)
    else:
        form = JoinChallengeForm(request.user)

    return render(request, "challenges/join.html", {"form": form, "error": error})


@login_required
@require_POST
def delete_challenge_view(request, pk: int):
    challenge = get_object_or_404(Challenge, pk=pk, creator=request.user)
    challenge.delete()
    return redirect("challenges:list")


@login_required
@require_POST
def leave_challenge_view(request, pk: int):
    participant = get_object_or_404(
        ChallengeParticipant,
        pk=pk,
        user=request.user,
    )
    participant.delete()
    return redirect("challenges:list")
