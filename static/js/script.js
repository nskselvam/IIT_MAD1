// Small UI improvements only - core features work without JavaScript

document.addEventListener("DOMContentLoaded", function () {

    // highlight the current page link in the navbar
    document.querySelectorAll(".navbar .nav-link").forEach(function (link) {
        if (link.pathname === window.location.pathname) {
            link.classList.add("active");
        }
    });

    // ask for confirmation before any delete / deactivate action
    document.querySelectorAll("form").forEach(function (form) {
        if (form.querySelector("button.btn-outline-danger")) {
            form.addEventListener("submit", function (event) {
                if (!confirm("Are you sure?")) {
                    event.preventDefault();
                }
            });
        }
    });

    // auto hide success/error messages after 3 seconds
    document.querySelectorAll(".alert:not(.alert-warning)").forEach(function (alert) {
        setTimeout(function () {
            alert.style.transition = "opacity 0.5s";
            alert.style.opacity = "0";
            setTimeout(function () { alert.remove(); }, 500);
        }, 3000);
    });
});
