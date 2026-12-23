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
    const testCasesJson = document.getElementById("testCasesJson");
    const testImportStatus = document.getElementById("testImportStatus");
    const saveButton = form?.querySelector(".save-button");
    let isSubmitting = false;
    let isDirty = false;

    if (!form) return;

    // A small, local-only Markdown preview: typing never triggers a request.
    function appendInlineMarkdown(parent, text) {
        const pattern = /(\\\([\s\S]*?\\\)|\\\[[\s\S]*?\\\]|\$\$[\s\S]*?\$\$|\$[^$\n]+\$|\*\*[^*]+\*\*|`[^`]+`|\*[^*]+\*|_[^_]+_)/g;
        let cursor = 0;
        for (const match of text.matchAll(pattern)) {
            parent.append(document.createTextNode(text.slice(cursor, match.index)));
            const token = match[0];
            if (token.startsWith("\\(") || token.startsWith("\\[") || token.startsWith("$")) {
                parent.append(document.createTextNode(token));
                cursor = match.index + token.length;
                continue;
            }
            const node = token.startsWith("**") ? document.createElement("strong")
                : token.startsWith("`") ? document.createElement("code")
                : document.createElement("em");
            node.textContent = token.startsWith("**") ? token.slice(2, -2) : token.slice(1, -1);
            parent.append(node);
            cursor = match.index + token.length;
        }
        parent.append(document.createTextNode(text.slice(cursor)));
    }

    function renderLocalMarkdown(source) {
        previewDescription.replaceChildren();
        const lines = source.split(/\r?\n/);
        let paragraph = [];
        let list = null;
        let codeLines = null;
        const flushParagraph = () => {
            if (!paragraph.length) return;
            const p = document.createElement("p");
            appendInlineMarkdown(p, paragraph.join(" "));
            previewDescription.append(p);
            paragraph = [];
        };
        const closeList = () => { list = null; };

        for (const line of lines) {
            if (line.trim().startsWith("```")) {
                flushParagraph(); closeList();
                if (codeLines) {
                    const pre = document.createElement("pre");
                    const code = document.createElement("code");
                    code.textContent = codeLines.join("\n");
                    pre.append(code); previewDescription.append(pre); codeLines = null;
                } else codeLines = [];
                continue;
            }
            if (codeLines) { codeLines.push(line); continue; }
            if (!line.trim()) { flushParagraph(); closeList(); continue; }

            const heading = line.match(/^\s{0,3}(#{1,6})\s+(.+)$/);
            const item = line.match(/^\s*([-*+] |\d+[.)] )(.+)$/);
            const quote = line.match(/^\s*>\s?(.*)$/);
            if (heading || item || quote || /^\s*---+\s*$/.test(line)) flushParagraph();
            if (heading) {
                closeList();
                const h = document.createElement(`h${heading[1].length}`);
                appendInlineMarkdown(h, heading[2]); previewDescription.append(h);
            } else if (item) {
                const ordered = /^\d/.test(item[1]);
                const tag = ordered ? "ol" : "ul";
                if (!list || list.tagName.toLowerCase() !== tag) {
                    closeList(); list = document.createElement(tag); previewDescription.append(list);
                }
                const li = document.createElement("li");
                appendInlineMarkdown(li, item[2]); list.append(li);
            } else if (quote) {
                closeList(); const blockquote = document.createElement("blockquote");
                appendInlineMarkdown(blockquote, quote[1]); previewDescription.append(blockquote);
            } else if (/^\s*---+\s*$/.test(line)) {
                closeList(); previewDescription.append(document.createElement("hr"));
            } else {
                closeList(); paragraph.push(line.trim());
            }
        }
        if (codeLines) {
            const pre = document.createElement("pre"); const code = document.createElement("code");
            code.textContent = codeLines.join("\n"); pre.append(code); previewDescription.append(pre);
        }
        flushParagraph();
        document.dispatchEvent(new CustomEvent("arpacode:math-updated"));
    }

    function updatePreview() {
        const title = titleInput.value.trim();
        const description = descriptionInput.value.trim();
        previewName.textContent = title || "Your problem title";
        renderLocalMarkdown(description || "Your problem statement will appear here as you write it. Add enough detail to make the challenge clear.");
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
        addTestButton.disabled = cards.length >= 100;
        addTestButton.innerHTML = cards.length >= 100
            ? "Maximum of 100 test cases reached"
            : '<span>＋</span> Add another test case';
    }

    titleInput.addEventListener("input", updatePreview);
    difficultyInput.addEventListener("change", updatePreview);
    descriptionInput.addEventListener("input", updatePreview);
    form.addEventListener("input", () => { isDirty = true; });
    form.addEventListener("change", () => { isDirty = true; });

    addTestButton.addEventListener("click", () => {
        testList.append(testTemplate.content.cloneNode(true));
        updateTestCards();
        isDirty = true;
        document.dispatchEvent(new CustomEvent("arpacode:content-updated"));
        testList.lastElementChild?.querySelector("textarea")?.focus();
    });

    testCasesJson?.addEventListener("change", async () => {
        const file = testCasesJson.files?.[0];
        if (!file) return;

        const setImportStatus = (message, state) => {
            testImportStatus.textContent = message;
            testImportStatus.dataset.state = state;
        };

        if (file.size > 1024 * 1024) {
            setImportStatus("JSON file must be 1 MB or smaller.", "error");
            testCasesJson.value = "";
            return;
        }

        try {
            const parsed = JSON.parse(await file.text());
            if (!parsed || typeof parsed !== "object" || Array.isArray(parsed)) {
                throw new Error("The top level must be an object with numbered keys.");
            }

            const keys = Object.keys(parsed);
            if (!keys.length) throw new Error("The JSON file contains no test cases.");
            if (keys.length > 100) throw new Error("A maximum of 100 test cases is allowed.");
            if (!keys.every((key) => /^\d+$/.test(key))) {
                throw new Error('Each test case key must be a number, such as "1" or "2".');
            }

            const importedTests = keys
                .sort((a, b) => Number(a) - Number(b))
                .map((key) => {
                    const test = parsed[key];
                    if (!test || typeof test !== "object" || Array.isArray(test)
                        || typeof test.input !== "string" || typeof test.output !== "string") {
                        throw new Error(`Test ${key} must contain string "input" and "output" fields.`);
                    }
                    return { input: test.input, output: test.output };
                });

            const cards = importedTests.map((test) => {
                const card = testTemplate.content.firstElementChild.cloneNode(true);
                card.querySelector('textarea[name="test_input[]"]').value = test.input;
                card.querySelector('textarea[name="test_output[]"]').value = test.output;
                return card;
            });
            testList.replaceChildren(...cards);
            updateTestCards();
            setImportStatus(`Imported ${cards.length} test case${cards.length === 1 ? "" : "s"}.`, "success");
            isDirty = true;
            document.dispatchEvent(new CustomEvent("arpacode:content-updated"));
        } catch (error) {
            setImportStatus(`Could not import JSON: ${error.message}`, "error");
        } finally {
            testCasesJson.value = "";
        }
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

