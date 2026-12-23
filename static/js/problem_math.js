(() => {
    const delimiters = [
        { left: "$$", right: "$$", display: true },
        { left: "\\[", right: "\\]", display: true },
        { left: "\\(", right: "\\)", display: false },
        { left: "$", right: "$", display: false },
    ];

    function renderMath(root = document) {
        if (typeof window.renderMathInElement !== "function") return;
        root.querySelectorAll(".markdown-body").forEach((element) => {
            window.renderMathInElement(element, {
                delimiters,
                throwOnError: false,
                trust: false,
                ignoredClasses: ["no-math", "katex"],
            });
        });
    }

    window.renderProblemMath = renderMath;
    document.addEventListener("DOMContentLoaded", () => renderMath());
    document.addEventListener("arpacode:math-updated", () => renderMath());
})();
