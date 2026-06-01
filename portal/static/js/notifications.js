/**
 * Mark notifications as read when opened from dropdown or list.
 */
(function () {
    function getCsrfToken() {
        const cookie = document.cookie
            .split(";")
            .map((c) => c.trim())
            .find((c) => c.startsWith("csrftoken="));
        return cookie ? decodeURIComponent(cookie.split("=")[1]) : "";
    }

    function updateBadgeCount(count) {
        const badge = document.querySelector(".notification-badge");
        if (count > 0) {
            if (badge) {
                badge.textContent = count;
            }
        } else if (badge) {
            badge.remove();
        }
        const menuBadge = document.querySelector(
            ".portal-notifications-menu .badge.rounded-pill"
        );
        if (menuBadge && count === 0) {
            menuBadge.remove();
        }
    }

    function markAsRead(url, notificationId) {
        const formData = new FormData();
        formData.append("csrfmiddlewaretoken", getCsrfToken());

        return fetch(url, {
            method: "POST",
            headers: { "X-Requested-With": "XMLHttpRequest" },
            body: formData,
            credentials: "same-origin",
        })
            .then((res) => res.json())
            .then((data) => {
                if (data.ok) {
                    updateBadgeCount(data.unread_count);
                    document
                        .querySelectorAll(
                            `[data-notification-id="${notificationId}"]`
                        )
                        .forEach((el) => {
                            el.classList.remove(
                                "notification-unread",
                                "fw-semibold"
                            );
                            const row = el.closest(".notification-unread-row");
                            if (row) row.classList.remove("notification-unread-row");
                        });
                }
            })
            .catch(() => {});
    }

    document.querySelectorAll(".notification-link[data-mark-read-url]").forEach(
        (link) => {
            link.addEventListener("click", function (e) {
                const url = this.dataset.markReadUrl;
                const id = this.dataset.notificationId;
                if (!url || !id) return;

                const href = this.getAttribute("href");
                if (href && href !== "#") {
                    e.preventDefault();
                    markAsRead(url, id).finally(() => {
                        window.location.href = href;
                    });
                } else {
                    e.preventDefault();
                    markAsRead(url, id);
                }
            });
        }
    );
})();
