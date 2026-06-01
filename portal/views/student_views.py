"""Student-facing views."""
from django.contrib import messages
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from portal.decorators import student_required
from portal.forms import ProposalForm, TaskForm
from portal.models import Feedback, Proposal, StudentProfile, Task
from portal.services.notifications import notify_proposal_submitted
from portal.services.progress import update_project_progress


def _get_student_profile(user):
    return get_object_or_404(StudentProfile, user=user)


def _get_latest_proposal(profile):
    return profile.proposals.order_by("-submitted_at").first()


def _get_active_project(profile):
    approved = (
        profile.proposals.filter(status=Proposal.Status.APPROVED)
        .select_related("project")
        .first()
    )
    if not approved:
        return None
    return getattr(approved, "project", None)


def _get_student_task(request, pk):
    return get_object_or_404(
        Task.objects.select_related("project__proposal__student__user"),
        pk=pk,
        project__proposal__student__user=request.user,
    )


def _can_submit_proposal(profile):
    if profile.proposals.filter(status=Proposal.Status.PENDING).exists():
        return False
    if profile.proposals.filter(status=Proposal.Status.APPROVED).exists():
        return False
    return True


@student_required
def dashboard(request):
    profile = _get_student_profile(request.user)
    latest_proposal = _get_latest_proposal(profile)
    project = _get_active_project(profile)
    feedback = None

    if project:
        update_project_progress(project)
        project.refresh_from_db()
        feedback = (
            Feedback.objects.filter(project=project)
            .select_related("admin")
            .first()
        )

    return render(
        request,
        "student/dashboard.html",
        {
            "latest_proposal": latest_proposal,
            "project": project,
            "can_submit": _can_submit_proposal(profile),
            "task_count": project.tasks.count() if project else 0,
            "feedback": feedback,
        },
    )


@student_required
def proposal(request):
    profile = _get_student_profile(request.user)
    pending = profile.proposals.filter(status=Proposal.Status.PENDING).first()

    if pending:
        return render(
            request,
            "student/proposal_status.html",
            {"proposal": pending, "can_submit": False},
        )

    approved = profile.proposals.filter(status=Proposal.Status.APPROVED).first()
    if approved:
        return render(
            request,
            "student/proposal_status.html",
            {
                "proposal": approved,
                "can_submit": False,
                "project": getattr(approved, "project", None),
            },
        )

    if request.method == "POST":
        if not _can_submit_proposal(profile):
            messages.error(request, "You cannot submit a new proposal at this time.")
            return redirect("portal:student_proposal")

        form = ProposalForm(request.POST)
        if form.is_valid():
            new_proposal = Proposal.objects.create(
                student=profile,
                title=form.cleaned_data["title"].strip(),
                description=form.cleaned_data["description"].strip(),
                status=Proposal.Status.PENDING,
            )
            notify_proposal_submitted(new_proposal)
            messages.success(
                request,
                "Your proposal has been submitted. An administrator will review it soon.",
            )
            return redirect("portal:student_proposal")
    else:
        form = ProposalForm()

    latest_rejected = profile.proposals.filter(status=Proposal.Status.REJECTED).first()
    return render(
        request,
        "student/proposal_form.html",
        {
            "form": form,
            "latest_rejected": latest_rejected,
        },
    )


@student_required
def project(request):
    profile = _get_student_profile(request.user)
    project_obj = _get_active_project(profile)

    if not project_obj:
        messages.info(
            request,
            "You need an approved proposal before you can manage project tasks.",
        )
        return redirect("portal:student_proposal")

    proposal_obj = project_obj.proposal

    if request.method == "POST" and request.POST.get("action") == "add_task":
        form = TaskForm(request.POST)
        if form.is_valid():
            Task.objects.create(
                project=project_obj,
                title=form.cleaned_data["title"],
                description=form.cleaned_data.get("description", "").strip(),
                deadline=form.cleaned_data["deadline"],
            )
            update_project_progress(project_obj)
            messages.success(request, "Task added successfully.")
            return redirect("portal:student_project")
    else:
        form = TaskForm()

    tasks = project_obj.tasks.all()
    today = timezone.localdate()
    completed_count = project_obj.tasks.filter(is_completed=True).count()
    feedback = (
        Feedback.objects.filter(project=project_obj).select_related("admin").first()
    )

    return render(
        request,
        "student/project.html",
        {
            "project": project_obj,
            "proposal": proposal_obj,
            "tasks": tasks,
            "form": form,
            "today": today,
            "completed_count": completed_count,
            "feedback": feedback,
        },
    )


@student_required
@require_POST
def task_toggle(request, pk):
    task = _get_student_task(request, pk)
    task.is_completed = not task.is_completed
    task.completed_at = timezone.now() if task.is_completed else None
    task.save(update_fields=["is_completed", "completed_at"])
    project_obj = update_project_progress(task.project)
    project_obj.refresh_from_db()

    if request.headers.get("X-Requested-With") == "XMLHttpRequest":
        return JsonResponse(
            {
                "ok": True,
                "task_id": task.pk,
                "is_completed": task.is_completed,
                "progress_percent": project_obj.progress_percent,
                "project_status": project_obj.status,
                "completed_count": project_obj.tasks.filter(is_completed=True).count(),
                "total_count": project_obj.tasks.count(),
            }
        )

    if task.is_completed:
        messages.success(request, f"Task “{task.title}” marked as completed.")
    else:
        messages.info(request, f"Task “{task.title}” marked as incomplete.")

    return redirect("portal:student_project")


@student_required
@require_POST
def task_delete(request, pk):
    task = _get_student_task(request, pk)
    title = task.title
    project_obj = task.project
    task.delete()
    update_project_progress(project_obj)
    messages.success(request, f"Task “{title}” deleted.")
    return redirect("portal:student_project")
