"""Project progress calculation."""
from portal.models import Project


def update_project_progress(project):
    """
    Recompute progress_percent from completed tasks.
    Sets status to completed when all tasks are done (and at least one task exists).
    """
    tasks = project.tasks.all()
    total = tasks.count()

    if total == 0:
        project.progress_percent = 0
        if project.status == Project.Status.COMPLETED:
            project.status = Project.Status.ACTIVE
    else:
        completed = tasks.filter(is_completed=True).count()
        project.progress_percent = round((completed / total) * 100)
        if project.progress_percent == 100:
            project.status = Project.Status.COMPLETED
        elif project.status == Project.Status.COMPLETED:
            project.status = Project.Status.ACTIVE

    project.save(update_fields=["progress_percent", "status"])
    return project
