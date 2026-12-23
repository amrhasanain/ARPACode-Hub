(() => {
    const description = document.getElementById("problemDescription");
    const dialog = document.getElementById("translationSettings");
    const form = document.getElementById("translationSettingsForm");
    if (!description || !dialog || !form) return;

    const translateButton = document.getElementById("translateArabic");
    const originalButton = document.getElementById("showOriginal");
    const status = document.getElementById("descriptionTranslationStatus");
    const settingsStatus = document.getElementById("translationSettingsStatus");
    const original = description.innerHTML;
    let saved = !form.elements.api_key.required;
    let translated = null;
    let translateAfterSave = false;

    function message(element, text) {
        element.textContent = text;
        element.hidden = !text;
    }

    async function post(url, data) {
        const response = await fetch(url, { method: "POST", body: data });
        const payload = await response.json().catch(() => ({}));
        if (!response.ok) throw new Error(payload.error || "Request failed. Please try again.");
        return payload;
    }

    document.getElementById("openTranslationSettings").addEventListener("click", () => {
        message(settingsStatus, "");
        dialog.showModal();
    });
    document.getElementById("closeTranslationSettings").addEventListener("click", () => dialog.close());
    dialog.addEventListener("close", () => {
        form.elements.api_key.value = "";
        translateAfterSave = false;
    });

    form.addEventListener("submit", async (event) => {
        event.preventDefault();
        const submit = form.querySelector('[type="submit"]');
        submit.disabled = true;
        try {
            await post(dialog.dataset.settingsUrl, new FormData(form));
            saved = true;
            translated = null;
            form.elements.api_key.required = false;
            form.elements.api_key.placeholder = "Leave blank to keep saved key";
            const shouldTranslate = translateAfterSave;
            dialog.close();
            message(status, "Provider settings saved for this session.");
            if (shouldTranslate) {
                translateButton.click();
            }
        } catch (error) {
            message(settingsStatus, error.message);
        } finally {
            submit.disabled = false;
        }
    });

    translateButton.addEventListener("click", async () => {
        if (!saved) {
            translateAfterSave = true;
            dialog.showModal();
            return;
        }
        translateButton.disabled = true;
        message(status, "Translating to Arabic…");
        try {
            if (!translated) {
                const data = new FormData();
                data.set("csrf_token", form.elements.csrf_token.value);
                translated = (await post(dialog.dataset.translateUrl, data)).description_html;
            }
            description.innerHTML = translated;
            description.setAttribute("dir", "rtl");
            description.setAttribute("lang", "ar");
            document.dispatchEvent(new CustomEvent("arpacode:math-updated"));
            originalButton.hidden = false;
            message(status, "");
        } catch (error) {
            message(status, error.message);
        } finally {
            translateButton.disabled = false;
        }
    });

    originalButton.addEventListener("click", () => {
        description.innerHTML = original;
        description.removeAttribute("dir");
        description.removeAttribute("lang");
        document.dispatchEvent(new CustomEvent("arpacode:math-updated"));
        originalButton.hidden = true;
        message(status, "");
    });
})();
