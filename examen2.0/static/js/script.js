document.addEventListener("DOMContentLoaded", () => {
    const themeToggle = document.getElementById("themeToggle");
    const themeIcon = document.getElementById("themeIcon");
    const sidebarToggle = document.getElementById("sidebarToggle");
    const body = document.body;

    const savedTheme = localStorage.getItem("funkos-theme") || "dark";
    body.setAttribute("data-theme", savedTheme);

    const syncThemeIcon = () => {
        if (!themeIcon) return;
        themeIcon.className = body.getAttribute("data-theme") === "light"
            ? "bi bi-sun"
            : "bi bi-moon-stars";
    };

    const createParticles = (x, y) => {
        const palette = ["#ffd800", "#d9272e", "#0058a3", "#ffffff"];
        const total = 4;
        for (let index = 0; index < total; index += 1) {
            const particle = document.createElement("span");
            const angle = (Math.PI * 2 * index) / total;
            const distance = 10 + Math.random() * 14;
            const size = 3 + Math.random() * 3;

            particle.className = "click-particle";
            particle.style.left = `${x}px`;
            particle.style.top = `${y}px`;
            particle.style.width = `${size}px`;
            particle.style.height = `${size}px`;
            particle.style.background = palette[index % palette.length];
            particle.style.setProperty("--tx", `${Math.cos(angle) * distance}px`);
            particle.style.setProperty("--ty", `${Math.sin(angle) * distance}px`);

            document.body.appendChild(particle);
            window.setTimeout(() => particle.remove(), 650);
        }
    };

    syncThemeIcon();

    themeToggle?.addEventListener("click", (event) => {
        const nextTheme = body.getAttribute("data-theme") === "light" ? "dark" : "light";
        body.setAttribute("data-theme", nextTheme);
        localStorage.setItem("funkos-theme", nextTheme);
        syncThemeIcon();
        createParticles(event.clientX, event.clientY);
    });

    sidebarToggle?.addEventListener("click", (event) => {
        document.querySelector(".sidebar")?.classList.toggle("is-open");
        createParticles(event.clientX, event.clientY);
    });

    document.addEventListener("pointerdown", (event) => {
        if (event.button !== 0) return;
        const target = event.target.closest("a, button, .nav-link, .icon-btn, .quick-link, .stat-card, .panel-card, .table-section");
        if (!target) return;
        createParticles(event.clientX, event.clientY);
    });
});
