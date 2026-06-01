/**
 * Update project progress bar without full page reload when toggling tasks.
 */
(function () {
    function getCsrfToken() {
        const cookie = document.cookie
            .split(";")
            .map((c) => c.trim())
            .find((c) => c.startsWith("csrftoken="));
        return cookie ? decodeURIComponent(cookie.split("=")[1]) : "";
    }

    function updateProgressUI(data) {
        const bar = document.getElementById("project-progress-bar");
        const label = document.getElementById("progress-percent-label");
        const summary = document.getElementById("progress-summary");
        const statusBadge = document.getElementById("project-status-badge");

        const percent = data.progress_percent;

        if (bar) {
            bar.style.width = percent + "%";
            bar.textContent = percent + "%";
            bar.classList.toggle("bg-success", percent === 100);
            bar.classList.toggle("bg-primary", percent !== 100);
            bar.setAttribute("aria-valuenow", percent);
        }
        if (label) {
            label.textContent = percent + "%";
        }
        if (summary) {
            const total = data.total_count;
            const completed = data.completed_count;
            summary.textContent =
                total +
                " task" +
                (total === 1 ? "" : "s") +
                " — " +
                completed +
                " completed";
        }
        if (statusBadge) {
            const isCompleted = data.project_status === "completed";
            statusBadge.textContent = isCompleted ? "Completed" : "Active";
            statusBadge.className =
                "status-badge status-badge-lg status-" +
                (isCompleted ? "completed" : "active");
        }
    }

    function updateTaskUI(taskId, isCompleted) {
        const item = document.getElementById("task-item-" + taskId);
        if (!item) return;

        const btn = item.querySelector(".task-check-btn");
        const icon = item.querySelector(".task-check-icon");
        const title = item.querySelector(".task-title");

        item.classList.toggle("task-item-done", isCompleted);
        if (btn) {
            btn.classList.toggle("btn-success", isCompleted);
            btn.classList.toggle("btn-outline-secondary", !isCompleted);
            btn.title = isCompleted ? "Mark incomplete" : "Mark complete";
        }
        if (icon) {
            icon.classList.toggle("bi-check-lg", isCompleted);
            icon.classList.toggle("bi-circle", !isCompleted);
        }
        if (title) {
            title.classList.toggle("text-decoration-line-through", isCompleted);
            title.classList.toggle("text-muted", isCompleted);
        }
    }

    document.querySelectorAll(".task-toggle-form").forEach((form) => {
        form.addEventListener("submit", function (e) {
            e.preventDefault();
            const taskId = this.dataset.taskId;
            const formData = new FormData(this);

            fetch(this.action, {
                method: "POST",
                headers: { "X-Requested-With": "XMLHttpRequest" },
                body: formData,
                credentials: "same-origin",
            })
                .then((res) => res.json())
                .then((data) => {
                    if (data.ok) {
                        updateProgressUI(data);
                        updateTaskUI(data.task_id, data.is_completed);
                    }
                })
                .catch(() => {
                    this.submit();
                });
        });
    });
})();
