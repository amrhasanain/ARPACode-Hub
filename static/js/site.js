(() => {
    const translations = [
        ["YOUR CODING SPACE", "مساحتك للبرمجة"],
        ["CODING CHALLENGES · OPEN FOR YOU", "تحديات برمجية · ابدأ الآن"],
        ["Make every idea a", "حوّل كل فكرة إلى"], ["solved problem.", "مسألة تم حلها."],
        ["Choose a challenge, write your code, and watch your solution come to life.", "اختر تحديًا، اكتب الكود، وشاهد حلك ينجح."],
        ["Browse challenges", "استكشف التحديات"],
        ["LIVE WORKSPACE", "مساحة عمل مباشرة"], ["PROBLEM STATEMENT", "وصف المسألة"],
        ["Sum of Two Numbers", "مجموع عددين"], ["Read two integers and print their sum.", "اقرأ عددين صحيحين واطبع مجموعهما."],
        ["Example", "مثال"], ["ALL TESTS PASSED", "نجحت كل الاختبارات"], ["PYTHON 3", "بايثون 3"],
        ["Build your next", "ابدأ فكرتك"], ["big idea.", "البرمجية الكبيرة."],
        ["Choose a challenge, write your solution, and keep getting better with every submission.", "اختَر تحديًا، اكتب حلك، وطوّر مهاراتك مع كل محاولة."],
        ["Explore problems", "استكشف المسائل"], ["WELCOME BACK", "أهلًا بعودتك"],
        ["THE CHALLENGE BOARD", "لوحة التحديات"], ["Problem library", "مكتبة المسائل"],
        ["Find the next problem worth solving.", "اختر المسألة التالية وابدأ الحل."],
        ["challenges", "تحديات"], ["available", "متاحة"], ["Search problems...", "ابحث عن مسألة..."],
        ["Filter by difficulty", "تصفية حسب الصعوبة"], ["All difficulties", "كل المستويات"],
        ["Easy", "سهل"], ["Medium", "متوسط"], ["Hard", "صعب"],
        ["problems", "مسائل"], ["Curated for curious minds", "تحديات لعقول فضولية"],
        ["Your challenge board is empty", "لوحة التحديات فارغة"],
        ["New problems will show up here when they are added.", "ستظهر المسائل الجديدة هنا عند إضافتها."],
        ["No matching problems", "لا توجد مسائل مطابقة"], ["Try another search term or difficulty.", "جرّب كلمة بحث أو مستوى صعوبة آخر."],
        ["Clear filters", "مسح عوامل التصفية"], ["Made for the joy of solving.", "صُنع لمحبي حل المسائل."],
        ["Create problem", "إنشاء مسألة"], ["Problems", "المسائل"],
        ["TEST CASE IMPORT", "استيراد حالات الاختبار"], ["JSON file format", "تنسيق ملف JSON"],
        ["JSON format", "تنسيق JSON"], ["Create", "إنشاء"], ["Breadcrumb", "مسار التنقل"],
        ["Put each test case under a numbered key. Each case needs input and output strings.", "ضع كل حالة اختبار تحت مفتاح مرقّم، وأضف نص المدخلات والمخرجات لكل حالة."],
        ["Example file", "ملف مثال"], ["Save this file with a .json extension, then upload it in the test cases section.", "احفظ الملف بامتداد JSON، ثم ارفعه في قسم حالات الاختبار."],
        ["Copy example", "نسخ المثال"], ["Copied", "تم النسخ"], ["Copy was blocked by the browser", "منع المتصفح النسخ"],
        ["Maximum 100 test cases · JSON file up to 1 MB", "الحد الأقصى 100 حالة اختبار · حجم ملف JSON حتى 1 ميجابايت"],
        ["Format rules", "قواعد التنسيق"], ["Use numbered keys such as 1, 2, and 3.", "استخدم مفاتيح مرقّمة مثل 1 و2 و3."],
        ["Each test case needs input and output values, both as strings.", "تحتاج كل حالة اختبار إلى قيمتين نصيتين للمدخلات والمخرجات."],
        ["Write line breaks inside a string as \\n.", "اكتب الانتقال إلى سطر جديد داخل النص بصيغة \\n."],
        ["Do not add a comma after the final test case.", "لا تضف فاصلة بعد حالة الاختبار الأخيرة."],
        ["Back to problem editor", "العودة إلى محرر المسألة"],
        ["JSON test case format — ARPACode", "تنسيق ملف اختبارات JSON — ARPACode"],
        ["Problem library", "مكتبة المسائل"], ["CODING CHALLENGE", "تحدٍ برمجي"],
        ["Problem statement", "وصف المسألة"], ["Take your time, think through the edge cases, and submit when you’re ready.", "فكّر في الحالات الطرفية، ثم أرسل حلك عندما تكون مستعدًا."],
        ["Translate to Arabic", "ترجم للعربية"], ["Provider settings", "إعدادات مزود الترجمة"],
        ["Show original", "عرض النص الأصلي"], ["Translation provider", "مزود الترجمة"],
        ["Enter an OpenAI-compatible API URL, model name, and key. Your key is saved for this session.", "أدخل رابط API المتوافق مع OpenAI واسم النموذج والمفتاح. يُحفظ المفتاح لهذه الجلسة."],
        ["Provider URL", "رابط المزود"], ["Model", "النموذج"], ["API key", "مفتاح API"],
        ["Save settings", "حفظ الإعدادات"], ["Enter API key", "أدخل مفتاح API"],
        ["Leave blank to keep saved key", "اتركه فارغًا للاحتفاظ بالمفتاح المحفوظ"],
        ["Model name", "اسم النموذج"], ["Translating to Arabic…", "جارٍ الترجمة للعربية…"],
        ["Provider settings saved for this session.", "تم حفظ إعدادات المزود لهذه الجلسة."],
        ["YOUR SOLUTION", "حلك"], ["Code workspace", "مساحة كتابة الكود"], ["WORKSPACE READY", "المحرر جاهز"],
        ["Language", "اللغة"], ["Python 3", "بايثون 3"], ["Reset", "إعادة ضبط"],
        ["Code stays in your browser", "يبقى الكود في متصفحك"], ["Ready to see how your solution performs?", "هل أنت مستعد لمعرفة نتيجة حلك؟"],
        ["Submit solution", "إرسال الحل"], ["to submit your solution", "لإرسال الحل"], ["Delete problem", "حذف المسألة"],
        ["Reset editor content", "إعادة ضبط المحرر"], ["Code editor", "محرر الكود"],
        ["Back to problem", "العودة إلى المسألة"], ["Back to problems", "العودة إلى المسائل"], ["Back to home", "العودة للرئيسية"],
        ["SUBMISSION REPORT", "تقرير الإرسال"], ["JUDGE RESULT", "نتيجة التحكيم"], ["NICE WORK", "عمل رائع"],
        ["KEEP DEBUGGING", "واصل تحسين الحل"], ["TEST CASES PASSED", "حالات الاختبار الناجحة"],
        ["Every test passed. Your solution is looking good.", "نجحت في كل الاختبارات. يبدو حلك ممتازًا."],
        ["Review your approach and give it another try.", "راجع طريقة الحل وحاول مرة أخرى."],
        ["Every submission is another step forward.", "كل محاولة تقرّبك من الحل."], ["Try again", "حاول مرة أخرى"],
        ["Create a problem", "إنشاء مسألة"], ["CHALLENGE WORKSHOP", "إعداد التحدي"],
        ["Craft a clear challenge and give it the test cases it deserves.", "اكتب تحديًا واضحًا وأضف إليه حالات الاختبار المناسبة."],
        ["NEW CHALLENGE", "تحدٍ جديد"], ["Problem details", "تفاصيل المسألة"],
        ["Start with the information solvers will see.", "أضف المعلومات التي ستظهر لمن يحل المسألة."],
        ["Problem title", "عنوان المسألة"], ["Keep it short and easy to remember.", "اجعل العنوان قصيرًا وسهل التذكر."],
        ["Difficulty", "الصعوبة"], ["Choose a level", "اختر المستوى"], ["Choose the expected skill level.", "حدد مستوى المهارة المتوقع."],
        ["Created by", "أنشأها"], ["This is linked to your account.", "مرتبط بحسابك."],
        ["Problem statement", "وصف المسألة"], ["Explain the task, input, output, and any constraints...", "اشرح المطلوب والمدخلات والمخرجات والقيود..."],
        ["Test cases", "حالات الاختبار"], ["Private examples used to check submitted solutions.", "أمثلة خاصة لفحص الحلول المرسلة."],
        ["TEST", "اختبار"], ["TESTS", "اختبارات"], ["Test case", "حالة اختبار"], ["Input", "المدخلات"],
        ["Expected output", "المخرجات المتوقعة"], ["Input passed to the program", "المدخلات التي يستقبلها البرنامج"],
        ["Expected program output", "المخرجات المتوقعة من البرنامج"], ["Add another test case", "إضافة حالة اختبار"],
        ["Remove test case", "حذف حالة الاختبار"], ["Cancel", "إلغاء"], ["Save problem", "حفظ المسألة"],
        ["LIVE PREVIEW", "معاينة مباشرة"], ["SOLVER VIEW", "عرض الحلّال"],
        ["Your problem title", "عنوان المسألة"],
        ["Your problem statement will appear here as you write it. Add enough detail to make the challenge clear.", "سيظهر وصف المسألة هنا أثناء كتابته. أضف تفاصيل كافية لتوضيح المطلوب."],
        ["Test cases stay private and are only used by the judge.", "تظل حالات الاختبار مخفية ويستخدمها نظام التحكيم فقط."],
        ["Good problems are clear problems.", "المسائل الجيدة تبدأ بوصف واضح."],
        ["Describe the input and expected output, and include edge cases in your tests.", "اشرح المدخلات والمخرجات المتوقعة وأضف الحالات الطرفية إلى اختباراتك."],
        ["Add a title and problem description before saving.", "أضف عنوانًا ووصفًا للمسألة قبل الحفظ."],
        ["Choose a valid difficulty.", "اختر مستوى صعوبة صحيحًا."], ["Add at least one test case.", "أضف حالة اختبار واحدة على الأقل."],
        ["Each test case needs both an input and an expected output.", "كل حالة اختبار تحتاج إلى مدخلات ومخرجات متوقعة."],
        ["You can add up to 40 test cases.", "يمكنك إضافة 40 حالة اختبار كحد أقصى."],
        ["Page not found", "الصفحة غير موجودة"], ["This is not the web page you are looking for.", "الصفحة التي تبحث عنها غير موجودة."],
        ["Go back", "رجوع"], ["Navigation options", "خيارات التنقل"],
        ["If you landed here by mistake, head home and find your way again.", "إذا وصلت إلى هنا بالخطأ، ارجع إلى الصفحة الرئيسية."],
        ["تسجيل الدخول", "Log in"], ["إنشاء حساب جديد", "Create an account"],
        ["انضم إلينا وابدأ رحلتك في البرمجة", "Join us and start your coding journey"],
        ["البريد الإلكتروني", "Email address"], ["اسم المستخدم", "Username"], ["كلمة المرور", "Password"],
        ["دخول", "Log in"], ["إنشاء الحساب", "Create account"], ["لديك حساب بالفعل؟", "Already have an account?"],
        ["سجّل الدخول", "Log in"], ["موقع تقدر تتعلم من خلاله البرمجة بالتطبيق الفعلي", "Learn programming by building real solutions"],
        ["حساب جديد", "Create account"], ["English", "English"], ["عربي", "Arabic"],
        ["Please fill in all fields", "يرجى ملء كل الحقول"], ["This email is already used", "هذا البريد الإلكتروني مستخدم بالفعل"],
        ["This username is already used", "اسم المستخدم مستخدم بالفعل"], ["Invalid username, password or email", "اسم المستخدم أو كلمة المرور أو البريد غير صحيح"],
        ["Problem", "المسألة"], ["Passed", "الناجح"], ["from", "من"],
        ["Accepted", "مقبول"], ["Wrong Answer", "إجابة خاطئة"], ["Runtime Error", "خطأ أثناء التشغيل"],
        ["Compilation Error", "خطأ في الترجمة"], ["Judge Error", "خطأ في نظام التحكيم"], ["Executed", "تم التنفيذ"],
        ["Could not connect to Wandbox", "تعذر الاتصال بخدمة التشغيل"], ["Judge error", "خطأ في نظام التحكيم"],
        ["Problem deleted successfully.", "تم حذف المسألة بنجاح."], ["Maximum of 40 test cases reached", "وصلت إلى الحد الأقصى، وهو 40 حالة اختبار."],
        ["Contests", "المسابقات"], ["Create contest", "إنشاء مسابقة"], ["Manage admins", "إدارة المشرفين"],
        ["COMPETE · LEARN · IMPROVE", "نافس · تعلّم · تطوّر"], ["Join a timed challenge and see how you rank.", "شارك في تحدٍ بوقت محدد وتابع ترتيبك."],
        ["No contests yet", "لا توجد مسابقات بعد"], ["New contests will appear here when an admin creates one.", "ستظهر المسابقات هنا عندما ينشئ المشرف مسابقة."],
        ["problems", "مسائل"], ["participants", "مشاركون"], ["View contest →", "عرض المسابقة ←"],
        ["All contests", "كل المسابقات"], ["STARTS · CAIRO TIME", "البداية · توقيت القاهرة"], ["DURATION", "المدة"], ["ENDS · CAIRO TIME", "النهاية · توقيت القاهرة"],
        ["minutes", "دقيقة"], ["CHALLENGE SET", "المسائل"], ["Problems", "المسائل"], ["total", "الإجمالي"],
        ["Join contest", "انضم للمسابقة"], ["Join before opening problems or submitting solutions.", "انضم قبل فتح المسائل أو إرسال الحلول."],
        ["Login to join", "سجّل الدخول للانضمام"], ["You need an account to participate.", "تحتاج إلى حساب للمشاركة."],
        ["You are registered for this contest.", "أنت مسجل في هذه المسابقة."], ["Available during contest", "متاحة أثناء المسابقة"], ["Contest ended", "انتهت المسابقة"],
        ["Open →", "افتح ←"], ["LIVE RANKING", "الترتيب المباشر"], ["Standings", "الترتيب"], ["players", "لاعبون"],
        ["Player", "المتسابق"], ["Solved", "حلّ"], ["Score", "النقاط"], ["No participants yet.", "لا يوجد مشاركون بعد."],
        ["Created by", "أنشأها"], ["You have contest admin access.", "لديك صلاحية إدارة المسابقات."],
        ["ADMIN WORKSPACE", "لوحة المشرف"], ["Create your problems first, then add their IDs below.", "أنشئ المسائل أولًا، ثم أضف أرقامها بالأسفل."],
        ["Contest title", "عنوان المسابقة"], ["Description", "الوصف"], ["What should participants know?", "ماذا ينبغي أن يعرف المشاركون؟"],
        ["Start time", "موعد البداية"], ["Cairo local time", "توقيت القاهرة"], ["Duration", "المدة"], ["minutes, up to 1440", "بالدقائق، حتى 1440"],
        ["Problem IDs", "أرقام المسائل"], ["Enter IDs separated by commas, spaces, or new lines.", "أدخل الأرقام وافصل بينها بفواصل أو مسافات أو أسطر."],
        ["Cancel", "إلغاء"], ["Create contest →", "إنشاء المسابقة ←"], ["PROBLEM LIBRARY", "مكتبة المسائل"], ["Available IDs", "الأرقام المتاحة"],
        ["Create problems before making a contest.", "أنشئ مسائل قبل إنشاء المسابقة."],
        ["ROOT ADMIN · THEARCH", "المشرف الرئيسي · TheArch"], ["Manage contest admins", "إدارة مشرفي المسابقات"],
        ["Only TheArch can grant or remove contest admin access.", "TheArch فقط يمكنه إضافة أو إزالة مشرفي المسابقات."],
        ["Account username", "اسم المستخدم"], ["Enter an existing username", "أدخل اسم مستخدم موجودًا"], ["Add contest admin", "إضافة مشرف مسابقات"],
        ["AUTHORIZED ACCOUNTS", "الحسابات المخولة"], ["Contest admins", "مشرفو المسابقات"], ["Added", "أُضيف في"], ["Remove", "إزالة"],
        ["No additional admins yet.", "لا يوجد مشرفون إضافيون بعد."], ["Contest created successfully.", "تم إنشاء المسابقة بنجاح."],
        ["Delete contest", "حذف المسابقة"], ["Contest deleted successfully.", "تم حذف المسابقة بنجاح."],
        ["Contest admin added.", "تمت إضافة مشرف المسابقات."], ["That contest admin could not be found.", "تعذر العثور على مشرف المسابقات."],
        ["Problem visibility", "ظهور المسألة"], ["Public", "عامة"], ["Hidden", "مخفية"],
        ["Hidden — contest use", "مخفية — للمسابقة"], ["Hidden problems are only visible to you and admins until published.", "المسائل المخفية لا تظهر إلا لك وللمشرفين حتى نشرها."],
        ["Choose a valid problem visibility.", "اختر حالة ظهور صحيحة للمسألة."],
        ["Publish problem", "نشر المسألة"], ["Make hidden", "إخفاء المسألة"], ["Make public", "اجعلها عامة"],
        ["Hidden problem", "مسألة مخفية"], ["Details appear when the contest starts.", "ستظهر التفاصيل عند بدء المسابقة."],
        ["This problem is attached to a future contest and cannot be published yet.", "هذه المسألة مرتبطة بمسابقة قادمة، ولا يمكن نشرها الآن."],
        ["This problem is also assigned to a contest that has not started.", "هذه المسألة مضافة أيضًا إلى مسابقة لم تبدأ بعد."],
        ["A contest problem can only be published after the contest starts.", "لا يمكن نشر مسألة المسابقة إلا بعد بدايتها."],
        ["Problem is now public.", "أصبحت المسألة عامة."], ["Problem is now hidden.", "أصبحت المسألة مخفية."],
        ["This problem is attached to a contest. A contest admin must delete that contest before the problem can be deleted.", "هذه المسألة مرتبطة بمسابقة. يجب على مشرف المسابقات حذفها أولًا قبل حذف المسألة."],
        ["Edit problem", "تعديل المسألة"], ["Edit", "تعديل"], ["EDIT CHALLENGE", "تعديل التحدي"],
        ["Update the statement, tests, time limit, or visibility.", "عدّل وصف المسألة أو الاختبارات أو المهلة أو حالة الظهور."],
        ["Save changes", "حفظ التعديلات"], ["Problem updated successfully.", "تم تحديث المسألة بنجاح."],
        ["A problem cannot be edited while its contest is live.", "لا يمكن تعديل المسألة أثناء جريان المسابقة."],
        ["Keep this problem hidden until its contest starts.", "أبقِ المسألة مخفية حتى تبدأ المسابقة."],
        ["This contest has ended, so registration is closed.", "انتهت المسابقة، لذلك التسجيل مغلق."], ["You are registered for this contest.", "تم تسجيلك في المسابقة."],
    ];
    const enToAr = new Map(translations);
    const arToEn = new Map(translations.map(([en, ar]) => [ar, en]));

    const root = document.documentElement;
    let language = safeGet("arpacode-language") || "en";
    let theme = safeGet("arpacode-theme") || "light";

    function safeGet(key) {
        try { return localStorage.getItem(key); } catch (_) { return null; }
    }
    function safeSet(key, value) {
        try { localStorage.setItem(key, value); } catch (_) { /* preferences still work for this page */ }
    }
    function dictionaryFor(lang) { return lang === "ar" ? enToAr : arToEn; }
    function translateValue(value, dictionary) {
        const trimmed = value.trim();
        if (dictionary.has(trimmed)) return value.replace(trimmed, dictionary.get(trimmed));
        if (dictionary === enToAr) {
            const contestCounts = trimmed.match(/^(\d+) problems? · (\d+) participants?$/i);
            if (contestCounts) return `${contestCounts[1]} مسائل · ${contestCounts[2]} مشاركين`;
            const problemTotal = trimmed.match(/^(\d+) total$/i);
            if (problemTotal) return `${problemTotal[1]} إجمالي`;
            const playerCount = trimmed.match(/^(\d+) players?$/i);
            if (playerCount) return `${playerCount[1]} لاعبًا`;
            const minuteCount = trimmed.match(/^(\d+) minutes?$/i);
            if (minuteCount) return `${minuteCount[1]} دقيقة`;
            const state = { Upcoming: "قادمة", Live: "جارية", Ended: "منتهية" }[trimmed];
            if (state) return state;
            const caseNumber = trimmed.match(/^Test case\s+(\d+)$/i);
            if (caseNumber) return `حالة اختبار ${caseNumber[1]}`;
            const testLabel = trimmed.match(/^TEST\s+(\d+)$/i);
            if (testLabel) return `اختبار ${testLabel[1]}`;
            const testCount = trimmed.match(/^(\d+)\s+(TEST|TESTS)$/i);
            if (testCount) return `${testCount[1]} ${testCount[1] === "1" ? "اختبار" : "اختبارات"}`;
            const problemCard = trimmed.match(/^(.+)\s+—\s+prepared by\s+(.+)\s+—\s+(Easy|Medium|Hard)$/i);
            if (problemCard) return `${problemCard[1]} — إعداد ${problemCard[2]} — ${enToAr.get(problemCard[3])}`;
        }
        if (dictionary === arToEn) {
            const contestCounts = trimmed.match(/^(\d+) مسائل · (\d+) مشاركين$/);
            if (contestCounts) return `${contestCounts[1]} problems · ${contestCounts[2]} participants`;
            const problemTotal = trimmed.match(/^(\d+) إجمالي$/);
            if (problemTotal) return `${problemTotal[1]} total`;
            const playerCount = trimmed.match(/^(\d+) لاعبًا$/);
            if (playerCount) return `${playerCount[1]} players`;
            const minuteCount = trimmed.match(/^(\d+) دقيقة$/);
            if (minuteCount) return `${minuteCount[1]} minutes`;
            const state = { "قادمة": "Upcoming", "جارية": "Live", "منتهية": "Ended" }[trimmed];
            if (state) return state;
            const caseNumber = trimmed.match(/^حالة اختبار\s+(\d+)$/);
            if (caseNumber) return `Test case ${caseNumber[1]}`;
            const testLabel = trimmed.match(/^اختبار\s+(\d+)$/);
            if (testLabel) return `TEST ${testLabel[1]}`;
            const testCount = trimmed.match(/^(\d+)\s+(اختبار|اختبارات)$/);
            if (testCount) return `${testCount[1]} ${testCount[1] === "1" ? "TEST" : "TESTS"}`;
            const problemCard = trimmed.match(/^(.+)\s+—\s+إعداد\s+(.+)\s+—\s+(سهل|متوسط|صعب)$/);
            if (problemCard) return `${problemCard[1]} — prepared by ${problemCard[2]} — ${arToEn.get(problemCard[3])}`;
        }
        return value;
    }
    function translatePage() {
        const dict = dictionaryFor(language);
        const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
        let node;
        while ((node = walker.nextNode())) {
            const parent = node.parentElement;
            if (!parent || parent.closest("script,style,textarea,code,.monaco-editor,.site-controls,.markdown-body")) continue;
            node.nodeValue = translateValue(node.nodeValue, dict);
        }
        document.querySelectorAll("[placeholder],[title],[aria-label]").forEach((element) => {
            for (const attr of ["placeholder", "title", "aria-label"]) {
                const value = element.getAttribute(attr);
                if (value) element.setAttribute(attr, translateValue(value, dict));
            }
        });
        root.lang = language;
        root.dir = language === "ar" ? "rtl" : "ltr";
        document.title = translateValue(document.title, dict);
        safeSet("arpacode-language", language);
        updateControls();
        document.dispatchEvent(new CustomEvent("arpacode:language-changed", { detail: { language } }));
    }
    function updateControls() {
        const langButton = document.getElementById("siteLanguageToggle");
        const themeButton = document.getElementById("siteThemeToggle");
        dock.setAttribute("aria-label", language === "en" ? "Display preferences" : "إعدادات العرض");
        if (langButton) {
            langButton.textContent = language === "en" ? "العربية" : "English";
            langButton.setAttribute("aria-label", language === "en" ? "Switch to Arabic" : "التبديل إلى الإنجليزية");
        }
        if (themeButton) {
            const dark = theme === "dark";
            themeButton.textContent = dark
                ? (language === "en" ? "☼ Light theme" : "☼ المظهر الفاتح")
                : (language === "en" ? "◐ Dark theme" : "◐ المظهر الداكن");
            themeButton.setAttribute("aria-pressed", String(dark));
        }
    }
    function setTheme(nextTheme) {
        theme = nextTheme;
        root.dataset.theme = theme;
        safeSet("arpacode-theme", theme);
        updateControls();
    }

    const dock = document.createElement("div");
    dock.className = "site-controls";
    dock.setAttribute("role", "group");
    dock.setAttribute("aria-label", "Display preferences");
    dock.innerHTML = '<button class="site-control site-language" id="siteLanguageToggle" type="button"></button><button class="site-control" id="siteThemeToggle" type="button"></button>';
    document.body.append(dock);
    document.getElementById("siteLanguageToggle").addEventListener("click", () => {
        language = language === "en" ? "ar" : "en";
        translatePage();
    });
    document.getElementById("siteThemeToggle").addEventListener("click", () => setTheme(theme === "dark" ? "light" : "dark"));
    document.addEventListener("arpacode:content-updated", translatePage);

    root.dataset.theme = theme;
    translatePage();
})();


