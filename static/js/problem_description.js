(() => {
    const description = document.getElementById("problemDescription");
    const status = document.getElementById("descriptionTranslationStatus");
    if (!description || !status) return;

    const sourceLanguage = description.dataset.sourceLanguage;
    const originalHtml = description.innerHTML;
    const translations = new Map();
    const requests = new Map();

    function showStatus(message) {
        status.textContent = message;
        status.hidden = !message;
    }

    async function displayLanguage(language) {
        const target = language === "ar" ? "ar" : "en";
        if (target === sourceLanguage) {
            description.innerHTML = originalHtml;
            showStatus("");
            return;
        }
        if (translations.has(target)) {
            description.innerHTML = translations.get(target);
            showStatus("");
            return;
        }

        showStatus(target === "ar" ? "جارٍ ترجمة الوصف…" : "Translating description…");
        try {
            let request = requests.get(target);
            if (!request) {
                const url = new URL(description.dataset.translationUrl, window.location.href);
                url.searchParams.set("language", target);
                request = fetch(url).then(async (response) => {
                    const payload = await response.json();
                    if (!response.ok) throw new Error(payload.error || "Translation failed");
                    return payload.description_html;
                });
                requests.set(target, request);
            }
            const translatedHtml = await request;
            translations.set(target, translatedHtml);
            if (document.documentElement.lang === target) {
                description.innerHTML = translatedHtml;
                showStatus("");
            }
        } catch (error) {
            requests.delete(target);
            if (document.documentElement.lang === target) {
                showStatus(target === "ar"
                    ? "تعذرت الترجمة الآن. جرّب مرة أخرى لاحقًا."
                    : "Translation is unavailable right now. Try again later.");
            }
            console.error("Problem description translation failed:", error);
        }
    }

    document.addEventListener("arpacode:language-changed", (event) => {
        displayLanguage(event.detail?.language || document.documentElement.lang);
    });
    displayLanguage(document.documentElement.lang);
})();
