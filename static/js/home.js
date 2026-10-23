(() => {
    const search = document.getElementById("problemSearch");
    const difficulty = document.getElementById("difficultyFilter");
    const cards = [...document.querySelectorAll(".problem-card")];
    const count = document.getElementById("visibleCount");
    const emptyState = document.getElementById("emptyState");
    const clearFilters = document.getElementById("clearFilters");
    if (!search || !difficulty) return;

    function updateCards() {
        const term = search.value.trim().toLocaleLowerCase();
        const selected = difficulty.value;
        let visible = 0;
        for (const card of cards) {
            const matches = card.dataset.search.includes(term)
                && (selected === "all" || card.dataset.difficulty === selected);
            card.hidden = !matches;
            if (matches) visible++;
        }
        if (count) count.textContent = visible;
        if (emptyState) emptyState.hidden = cards.length === 0 || visible !== 0;
    }

    search.addEventListener("input", updateCards);
    difficulty.addEventListener("change", updateCards);
    clearFilters?.addEventListener("click", () => {
        search.value = "";
        difficulty.value = "all";
        updateCards();
        search.focus();
    });
    document.addEventListener("keydown", (event) => {
        if (event.key === "/" && !["INPUT", "TEXTAREA", "SELECT"].includes(document.activeElement.tagName)) {
            event.preventDefault();
            search.focus();
        }
        if (event.key === "Escape" && document.activeElement === search) {
            search.value = "";
            updateCards();
            search.blur();
        }
    });
})();
