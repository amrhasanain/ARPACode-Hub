(() => {
    const form = document.getElementById("problemForm");
    const titleInput = document.getElementById("problemName");
    const difficultyInput = document.getElementById("difficulty");
    const descriptionInput = document.getElementById("description");
    const previewName = document.getElementById("previewName");
    const previewDifficulty = document.getElementById("previewDifficulty");
    const previewDescription = document.getElementById("previewDescription");
    const descriptionCount = document.getElementById("descriptionCount");
    const testList = document.getElementById("testCases");
    const testTemplate = document.getElementById("testCaseTemplate");
    const addTestButton = document.getElementById("addTest");
    const testCount = document.getElementById("testCount");
    const saveButton = form?.querySelector(".save-button");
    let isSubmitting = false;
    let isDirty = false;

    if (!form) return;

    function updatePreview() {
        const title = titleInput.value.trim();
        const description = descriptionInput.value.trim();
        previewName.textContent = title || "Your problem title";
        previewDescription.textContent = description || "Your problem statement will appear here as you write it. Add enough detail to make the challenge clear.";
        const difficulty = difficultyInput.value;
        previewDifficulty.textContent = difficulty || "Difficulty";
        previewDifficulty.className = "difficulty-chip" + (difficulty ? ` difficulty-${difficulty.toLowerCase()}` : "");
        descriptionCount.textContent = descriptionInput.value.length;
    }

    function updateTestCards() {
        const cards = [...testList.querySelectorAll("[data-test-card]")];
        testCount.textContent = `${cards.length} ${cards.length === 1 ? "TEST" : "TESTS"}`;
        cards.forEach((card, index) => {
            card.querySelector(".test-index").textContent = `TEST ${String(index + 1).padStart(2, "0")}`;
            card.querySelector(".test-card-heading strong").textContent = `Test case ${index + 1}`;
            const removeButton = card.querySelector("[data-remove-test]");
            removeButton.disabled = cards.length === 1;
            removeButton.setAttribute("aria-label", `Remove test case ${index + 1}`);
        });
    }

    titleInput.addEventListener("input", updatePreview);
    difficultyInput.addEventListener("change", updatePreview);
    descriptionInput.addEventListener("input", updatePreview);
    form.addEventListener("input", () => { isDirty = true; });
    form.addEventListener("change", () => { isDirty = true; });

    addTestButton.addEventListener("click", () => {
        if (testList.querySelectorAll("[data-test-card]").length >= 40) {
            addTestButton.disabled = true;
            addTestButton.textContent = "Maximum of 40 test cases reached";
            return;
        }
        testList.append(testTemplate.content.cloneNode(true));
        updateTestCards();
        isDirty = true;
        testList.lastElementChild?.querySelector("textarea")?.focus();
    });

    testList.addEventListener("click", (event) => {
        const removeButton = event.target.closest("[data-remove-test]");
        if (!removeButton || removeButton.disabled) return;
        removeButton.closest("[data-test-card]").remove();
        updateTestCards();
        isDirty = true;
    });

    form.addEventListener("submit", () => {
        isSubmitting = true;
        if (saveButton) {
            saveButton.disabled = true;
            saveButton.querySelector("span:first-child").textContent = "Saving…";
        }
    });

    window.addEventListener("beforeunload", (event) => {
        if (!isDirty || isSubmitting) return;
        event.preventDefault();
        event.returnValue = "";
    });

    updatePreview();
    updateTestCards();
})();
