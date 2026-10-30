(() => {
    const deleteForm = document.getElementById("deleteProblemForm");
    deleteForm?.addEventListener("submit", (event) => {
        const message = document.documentElement.lang === "ar"
            ? "هل تريد حذف هذه المسألة وكل حالات اختبارها؟ لا يمكن التراجع عن ذلك."
            : "Delete this problem and all of its test cases? This cannot be undone.";
        const confirmed = window.confirm(message);
        if (!confirmed) event.preventDefault();
    });
    const form = document.getElementById("solutionForm");
    const languageSelect = document.getElementById("language");
    const codeInput = document.getElementById("code");
    const resetButton = document.getElementById("resetCode");
    const errorBox = document.getElementById("editorError");
    const cursorInfo = document.getElementById("cursorInfo");
    const editorHost = document.getElementById("editor");
    const submitButton = form?.querySelector(".submit-button");
    if (!form || !languageSelect || !codeInput || !editorHost) return;

    const starterCode = {
        python: "# Write your solution here\n",
        cpp: "#include <iostream>\nusing namespace std;\n\nint main() {\n    // Write your solution here\n    return 0;\n}\n",
    };
    let editor = null;
    let fallback = null;
    const currentStarter = () => starterCode[languageSelect.value] || starterCode.python;
    const showError = (message) => {
        if (errorBox) { errorBox.textContent = message; errorBox.hidden = false; }
    };
    const clearError = () => { if (errorBox) errorBox.hidden = true; };
    const updateCursor = () => {
        const position = editor?.getPosition();
        if (position && cursorInfo) cursorInfo.textContent = `Ln ${position.lineNumber}, Col ${position.column}`;
    };
    function mountFallback() {
        fallback = document.createElement("textarea");
        fallback.className = "editor-fallback";
        fallback.setAttribute("aria-label", "Source code");
        fallback.spellcheck = false;
        fallback.value = starterCode.python;
        editorHost.replaceChildren(fallback);
        fallback.addEventListener("input", clearError);
    }

    if (window.require?.config) {
        window.require.config({ paths: { vs: "https://cdnjs.cloudflare.com/ajax/libs/monaco-editor/0.52.2/min/vs" } });
        window.require(["vs/editor/editor.main"], () => {
            editor = window.monaco.editor.create(editorHost, {
                value: starterCode.python,
                language: "python",
                theme: "vs-dark",
                automaticLayout: true,
                fontSize: 13,
                lineHeight: 21,
                tabSize: 4,
                minimap: { enabled: false },
                scrollBeyondLastLine: false,
                padding: { top: 16, bottom: 16 },
                cursorSmoothCaretAnimation: "on",
            });
            editor.onDidChangeCursorPosition(updateCursor);
            editor.onDidChangeModelContent(clearError);
        }, mountFallback);
    } else {
        mountFallback();
    }

    languageSelect.addEventListener("change", () => {
        clearError();
        if (editor && window.monaco) {
            window.monaco.editor.setModelLanguage(editor.getModel(), languageSelect.value);
            editor.setValue(currentStarter());
            editor.focus();
        } else if (fallback) {
            fallback.value = currentStarter();
            fallback.focus();
        }
    });
    resetButton?.addEventListener("click", () => {
        if (editor) editor.setValue(currentStarter());
        else if (fallback) fallback.value = currentStarter();
        clearError();
        editor?.focus();
        fallback?.focus();
    });
    form.addEventListener("submit", (event) => {
        const source = editor ? editor.getValue() : fallback?.value || "";
        if (!source.trim()) {
            event.preventDefault();
            showError(document.documentElement.lang === "ar"
                ? "أضف كود الحل قبل الإرسال."
                : "Add your solution code before submitting.");
            editor?.focus();
            fallback?.focus();
            return;
        }
        codeInput.value = source;
        if (submitButton) {
            submitButton.disabled = true;
            submitButton.querySelector("span:first-child").textContent = document.documentElement.lang === "ar" ? "جارٍ الإرسال…" : "Submitting…";
        }
    });
    form.addEventListener("keydown", (event) => {
        if ((event.ctrlKey || event.metaKey) && event.key === "Enter") {
            event.preventDefault();
            form.requestSubmit();
        }
    });
})();


