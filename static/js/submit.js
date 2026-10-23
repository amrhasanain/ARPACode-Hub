(() => {
    const ring = document.getElementById("scoreRing");
    const bar = document.getElementById("progressBar");
    if (!ring) return;
    const passed = Number(ring.dataset.passed) || 0;
    const total = Number(ring.dataset.total) || 0;
    const ratio = total > 0 ? Math.min(1, Math.max(0, passed / total)) : 0;
    requestAnimationFrame(() => {
        ring.style.setProperty("--progress", `${ratio * 360}deg`);
        if (bar) bar.style.width = `${ratio * 100}%`;
    });
})();
