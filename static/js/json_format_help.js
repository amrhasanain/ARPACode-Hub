(() => {
    const copyButton = document.getElementById("copyJsonExample");
    const code = document.getElementById("jsonExampleCode");
    const status = document.getElementById("jsonCopyStatus");
    if (!copyButton || !code || !status) return;

    copyButton.addEventListener("click", async () => {
        try {
            await navigator.clipboard.writeText(code.textContent.trim());
            status.textContent = document.documentElement.lang === "ar" ? "تم النسخ" : "Copied";
            copyButton.classList.add("is-copied");
            window.setTimeout(() => {
                status.textContent = "";
                copyButton.classList.remove("is-copied");
            }, 1800);
        } catch {
            status.textContent = document.documentElement.lang === "ar"
                ? "منع المتصفح النسخ"
                : "Copy was blocked by the browser";
        }
    });
})();
