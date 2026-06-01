"""Admin-facing views."""
from django.contrib import messages
from django.contrib.auth.models import Group
from django.db import transaction
from django.db.models import Max, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from portal.decorators import admin_required
from portal.forms import FeedbackForm, ProposalRejectForm, StudentCreateForm
from portal.models import Feedback, Project, Proposal, StudentProfile
from portal.services.notifications import (
    notify_feedback_submitted,
    notify_proposal_approved,
    notify_proposal_rejected,
)
from portal.services.progress import update_project_progress


def _project_last_activity(project):
    """Most recent task or proposal activity for display."""
    latest_task = project.tasks.aggregate(
        last_done=Max("completed_at"),
        last_created=Max("created_at"),
    )
    candidates = [
        latest_task["last_done"],
        latest_task["last_created"],
        project.proposal.submitted_at,
    ]
    candidates = [d for d in candidates if d is not None]
    return max(candidates) if candidates else project.proposal.submitted_at


@admin_required
def dashboard(request):
    student_count = StudentProfile.objects.count()
    pending_proposals = Proposal.objects.filter(status=Proposal.Status.PENDING).count()
    active_projects = Project.objects.filter(status=Project.Status.ACTIVE).count()
    completed_projects = Project.objects.filter(status=Project.Status.COMPLETED).count()
    awaiting_feedback = (
        Project.objects.filter(status=Project.Status.COMPLETED)
        .filter(feedback__isnull=True)
        .count()
    )

    recent_projects = (
        Project.objects.select_related("proposal__student__user", "proposal")
        .prefetch_related("tasks", "feedback")[:8]
    )
    for project in recent_projects:
        update_project_progress(project)
        project.last_activity = _project_last_activity(project)

    return render(
        request,
        "admin/dashboard.html",
        {
            "student_count": student_count,
            "pending_proposals": pending_proposals,
            "active_projects": active_projects,
            "completed_projects": completed_projects,
            "awaiting_feedback": awaiting_feedback,
            "recent_projects": recent_projects,
        },
    )


@admin_required
def students_list(request):
    students = StudentProfile.objects.select_related("user", "created_by").order_by(
        "-created_at"
    )
    return render(request, "admin/students_list.html", {"students": students})


@admin_required
def student_create(request):
    if request.method == "POST":
        form = StudentCreateForm(request.POST)
        if form.is_valid():
            with transaction.atomic():
                user = form.save()
                student_group, _ = Group.objects.get_or_create(name="Student")
                user.groups.add(student_group)
                StudentProfile.objects.create(
                    user=user,
                    student_id=form.cleaned_data.get("student_id", "").strip(),
                    created_by=request.user,
                )
            messages.success(
                request,
                f"Student account “{user.username}” was created successfully.",
            )
            return redirect("portal:students_list")
    else:
        form = StudentCreateForm()

    return render(request, "admin/student_create.html", {"form": form})


@admin_required
def proposals_list(request):
    status_filter = request.GET.get("status", "pending")
    proposals = Proposal.objects.select_related(
        "student__user", "reviewed_by"
    ).order_by("-submitted_at")

    if status_filter and status_filter != "all":
        proposals = proposals.filter(status=status_filter)

    counts = {
        "all": Proposal.objects.count(),
        "pending": Proposal.objects.filter(status=Proposal.Status.PENDING).count(),
        "approved": Proposal.objects.filter(status=Proposal.Status.APPROVED).count(),
        "rejected": Proposal.objects.filter(status=Proposal.Status.REJECTED).count(),
    }

    return render(
        request,
        "admin/proposals_list.html",
        {
            "proposals": proposals,
            "status_filter": status_filter,
            "counts": counts,
        },
    )


@admin_required
def proposal_review(request, pk):
    proposal = get_object_or_404(
        Proposal.objects.select_related("student__user"),
        pk=pk,
    )
    reject_form = ProposalRejectForm()

    if request.method == "POST":
        action = request.POST.get("action")

        if action == "approve":
            if proposal.status != Proposal.Status.PENDING:
                messages.warning(request, "This proposal has already been reviewed.")
                return redirect("portal:proposal_review", pk=pk)

            with transaction.atomic():
                proposal.status = Proposal.Status.APPROVED
                proposal.reviewed_by = request.user
                proposal.reviewed_at = timezone.now()
                proposal.save()
                Project.objects.get_or_create(
                    proposal=proposal,
                    defaults={
                        "status": Project.Status.ACTIVE,
                        "progress_percent": 0,
                    },
                )
                notify_proposal_approved(proposal)

            messages.success(
                request,
                f"Proposal “{proposal.title}” approved. Project workspace created for the student.",
            )
            return redirect("portal:proposals_list")

        if action == "reject":
            reject_form = ProposalRejectForm(request.POST)
            if reject_form.is_valid():
                if proposal.status != Proposal.Status.PENDING:
                    messages.warning(request, "This proposal has already been reviewed.")
                    return redirect("portal:proposal_review", pk=pk)

                proposal.status = Proposal.Status.REJECTED
                proposal.reviewed_by = request.user
                proposal.reviewed_at = timezone.now()
                proposal.admin_note = reject_form.cleaned_data["admin_note"].strip()
                proposal.save()
                notify_proposal_rejected(proposal)

                messages.success(request, f"Proposal “{proposal.title}” rejected.")
                return redirect("portal:proposals_list")

    project = getattr(proposal, "project", None)
    if project:
        update_project_progress(project)

    return render(
        request,
        "admin/proposal_review.html",
        {
            "proposal": proposal,
            "reject_form": reject_form,
            "project": project,
        },
    )


@admin_required
def projects_overview(request):
    status_filter = request.GET.get("status", "all")
    search_query = request.GET.get("q", "").strip()

    projects = (
        Project.objects.select_related(
            "proposal__student__user",
            "proposal",
        )
        .prefetch_related("tasks", "feedback")
        .annotate(
            last_task_done=Max("tasks__completed_at"),
            last_task_created=Max("tasks__created_at"),
        )
        .order_by("-proposal__submitted_at")
    )

    if status_filter in (Project.Status.ACTIVE, Project.Status.COMPLETED):
        projects = projects.filter(status=status_filter)

    if search_query:
        projects = projects.filter(
            Q(proposal__student__user__username__icontains=search_query)
            | Q(proposal__student__user__first_name__icontains=search_query)
            | Q(proposal__student__user__last_name__icontains=search_query)
            | Q(proposal__student__user__email__icontains=search_query)
            | Q(proposal__title__icontains=search_query)
        )

    project_list = list(projects)
    for project in project_list:
        update_project_progress(project)
        candidates = [
            project.last_task_done,
            project.last_task_created,
            project.proposal.submitted_at,
        ]
        candidates = [d for d in candidates if d is not None]
        project.last_activity = max(candidates) if candidates else project.proposal.submitted_at
        project.completed_task_count = sum(1 for t in project.tasks.all() if t.is_completed)
        project.total_task_count = project.tasks.count()

    counts = {
        "all": Project.objects.count(),
        "active": Project.objects.filter(status=Project.Status.ACTIVE).count(),
        "completed": Project.objects.filter(status=Project.Status.COMPLETED).count(),
        "awaiting_feedback": Project.objects.filter(
            status=Project.Status.COMPLETED, feedback__isnull=True
        ).count(),
    }

    return render(
        request,
        "admin/projects_overview.html",
        {
            "projects": project_list,
            "status_filter": status_filter,
            "search_query": search_query,
            "counts": counts,
            "today": timezone.localdate(),
        },
    )


@admin_required
def project_detail(request, pk):
    project = get_object_or_404(
        Project.objects.select_related(
            "proposal__student__user",
            "proposal__reviewed_by",
        ).prefetch_related("tasks", "feedback", "feedback__admin"),
        pk=pk,
    )
    update_project_progress(project)
    project.refresh_from_db()

    tasks = project.tasks.all()
    proposal = project.proposal
    student_user = proposal.student.user
    completed_count = tasks.filter(is_completed=True).count()
    feedback = getattr(project, "feedback", None)

    return render(
        request,
        "admin/project_detail.html",
        {
            "project": project,
            "proposal": proposal,
            "student_user": student_user,
            "tasks": tasks,
            "completed_count": completed_count,
            "today": timezone.localdate(),
            "feedback": feedback,
            "can_submit_feedback": (
                project.status == Project.Status.COMPLETED and feedback is None
            ),
        },
    )


@admin_required
def feedback_form(request, pk):
    project = get_object_or_404(
        Project.objects.select_related("proposal__student__user"),
        pk=pk,
    )
    update_project_progress(project)
    project.refresh_from_db()

    if project.status != Project.Status.COMPLETED:
        messages.warning(
            request,
            "Feedback can only be submitted when the project is 100% complete.",
        )
        return redirect("portal:project_detail", pk=pk)

    if hasattr(project, "feedback"):
        messages.info(request, "Feedback has already been submitted for this project.")
        return redirect("portal:project_detail", pk=pk)

    if request.method == "POST":
        form = FeedbackForm(request.POST)
        if form.is_valid():
            with transaction.atomic():
                feedback = Feedback.objects.create(
                    project=project,
                    admin=request.user,
                    comment=form.cleaned_data["comment"],
                    rating=form.cleaned_data.get("rating"),
                )
                notify_feedback_submitted(project, request.user.username, feedback)

            messages.success(
                request,
                f"Feedback sent to {project.proposal.student.user.username}.",
            )
            return redirect("portal:project_detail", pk=pk)
    else:
        form = FeedbackForm()

    return render(
        request,
        "admin/feedback_form.html",
        {
            "form": form,
            "project": project,
            "proposal": project.proposal,
            "student_user": project.proposal.student.user,
        },
    )
