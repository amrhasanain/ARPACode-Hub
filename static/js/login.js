const langToggleBtn = document.getElementById('langToggle');
        const langBtnText = document.getElementById('langBtnText');
        const pageTitle = document.getElementById('pageTitle');
        const emailLabel = document.getElementById('emailLabel');
        const usernameLabel = document.getElementById('usernameLabel');
        const passwordLabel = document.getElementById('passwordLabel');
        const submitBtn = document.getElementById('submitBtn');

        const translations = {
            ar: {
                dir: 'rtl', lang: 'ar', btnText: 'English',
                title: 'تسجيل الدخول', email: 'البريد الإلكتروني',
                username: 'اسم المستخدم', password: 'كلمة المرور', submit: 'دخول'
            },
            en: {
                dir: 'ltr', lang: 'en', btnText: 'عربي',
                title: 'ARPACode Log In', email: 'Email',
                username: 'Username', password: 'Password', submit: 'Submit'
            }
        };

        let currentLang = 'ar';
        langToggleBtn.addEventListener('click', () => {
            currentLang = currentLang === 'ar' ? 'en' : 'ar';
            const data = translations[currentLang];
            document.documentElement.setAttribute('dir', data.dir);
            document.documentElement.setAttribute('lang', data.lang);
            langBtnText.textContent = data.btnText;
            pageTitle.textContent = data.title;
            emailLabel.textContent = data.email;
            usernameLabel.textContent = data.username;
            passwordLabel.textContent = data.password;
            submitBtn.textContent = data.submit;
        });
