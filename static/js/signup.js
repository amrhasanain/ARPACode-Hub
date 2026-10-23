(function () {
            function starLayer(id, div, minR, maxR, speed, b) {
                const c = document.getElementById(id), ctx = c.getContext('2d');
                let stars = [], w, h;
                function resize() {
                    w = c.width = innerWidth; h = c.height = innerHeight;
                    stars = Array.from({ length: Math.floor((w * h) / div) }, () => ({
                        x: Math.random() * w, y: Math.random() * h,
                        r: minR + Math.random() * (maxR - minR),
                        p: Math.random() * Math.PI * 2,
                        s: 0.006 + Math.random() * speed,
                        hue: Math.random() < 0.12 ? (Math.random() < 0.5 ? '186,230,253' : '253,230,138') : '255,255,255',
                        b
                    }));
                }
                function draw() {
                    ctx.clearRect(0, 0, w, h);
                    for (const st of stars) {
                        st.p += st.s;
                        const a = st.b[0] + Math.abs(Math.sin(st.p)) * st.b[1];
                        ctx.beginPath(); ctx.arc(st.x, st.y, st.r, 0, 7);
                        ctx.fillStyle = 'rgba(' + st.hue + ',' + a.toFixed(2) + ')';
                        ctx.fill();
                    }
                    requestAnimationFrame(draw);
                }
                addEventListener('resize', resize); resize(); draw();
            }
            starLayer('starsFar', 9000, 0.25, 0.7, 0.008, [0.18, 0.35]);
            starLayer('starsMid', 22000, 0.5, 1.1, 0.014, [0.3, 0.5]);
            starLayer('starsNear', 90000, 0.9, 1.8, 0.02, [0.45, 0.55]);

            /* الشهب */
            const mc = document.getElementById('meteors'), mctx = mc.getContext('2d');
            let meteors = [];
            function mResize() { mc.width = innerWidth; mc.height = innerHeight; }
            addEventListener('resize', mResize); mResize();
            function spawn() {
                meteors.push({ x: Math.random() * mc.width * 0.8 + mc.width * 0.2, y: -20, len: 100 + Math.random() * 110, sp: 5 + Math.random() * 5, life: 1 });
                setTimeout(spawn, 1900 + Math.random() * 3600);
            }
            function mDraw() {
                mctx.clearRect(0, 0, mc.width, mc.height);
                meteors = meteors.filter(m => m.life > 0);
                for (const m of meteors) {
                    m.x -= m.sp; m.y += m.sp * 0.55; m.life -= 0.007;
                    const g = mctx.createLinearGradient(m.x, m.y, m.x + m.len, m.y - m.len * 0.55);
                    g.addColorStop(0, 'rgba(255,255,255,' + Math.max(0, m.life).toFixed(2) + ')');
                    g.addColorStop(1, 'rgba(255,255,255,0)');
                    mctx.strokeStyle = g; mctx.lineWidth = 1.6;
                    mctx.beginPath(); mctx.moveTo(m.x, m.y); mctx.lineTo(m.x + m.len, m.y - m.len * 0.55); mctx.stroke();
                }
                requestAnimationFrame(mDraw);
            }
            spawn(); mDraw();

            /* Parallax خفيف مع الماوس */
            const items = document.querySelectorAll('[data-depth]');
            let tx = 0, ty = 0, cx = 0, cy = 0;
            addEventListener('mousemove', e => {
                tx = e.clientX / innerWidth - 0.5;
                ty = e.clientY / innerHeight - 0.5;
            });
            (function tick() {
                cx += (tx - cx) * 0.04; cy += (ty - cy) * 0.04;
                for (const el of items) {
                    const d = parseFloat(el.dataset.depth);
                    el.style.translate = (cx * -d * 900) + 'px ' + (cy * -d * 900) + 'px';
                }
                requestAnimationFrame(tick);
            })();
        })();

const togglePass = document.getElementById('togglePass');
        const passwordInput = document.getElementById('passwordInput');
        const eyeOn = document.getElementById('eyeOn');
        const eyeOff = document.getElementById('eyeOff');
        togglePass.addEventListener('click', () => {
            const show = passwordInput.type === 'password';
            passwordInput.type = show ? 'text' : 'password';
            eyeOn.style.display = show ? 'none' : 'block';
            eyeOff.style.display = show ? 'block' : 'none';
        });

        const langToggleBtn = document.getElementById('langToggle');
        const langBtnText = document.getElementById('langBtnText');
        const pageTitle = document.getElementById('pageTitle');
        const pageSubtitle = document.getElementById('pageSubtitle');
        const emailLabel = document.getElementById('emailLabel');
        const usernameLabel = document.getElementById('usernameLabel');
        const passwordLabel = document.getElementById('passwordLabel');
        const submitBtn = document.getElementById('submitBtn');
        const haveAccount = document.getElementById('haveAccount');
        const loginLink = document.getElementById('loginLink');

        const translations = {
            ar: {
                dir: 'rtl',
                lang: 'ar',
                btnText: 'English',
                title: 'إنشاء حساب جديد',
                sub: 'انضم إلينا وابدأ رحلتك في البرمجة',
                email: 'البريد الإلكتروني',
                username: 'اسم المستخدم',
                password: 'كلمة المرور',
                submit: 'إنشاء الحساب',
                haveAccount: 'لديك حساب بالفعل؟',
                login: 'سجّل الدخول'
            },
            en: {
                dir: 'ltr',
                lang: 'en',
                btnText: 'عربي',
                title: 'ARPACode Sign Up',
                sub: 'Join us and start your coding journey',
                email: 'Email',
                username: 'Username',
                password: 'Password',
                submit: 'Create Account',
                haveAccount: 'Already have an account?',
                login: 'Log in'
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
            pageSubtitle.textContent = data.sub;
            emailLabel.textContent = data.email;
            usernameLabel.textContent = data.username;
            passwordLabel.textContent = data.password;
            submitBtn.textContent = data.submit;
            haveAccount.textContent = data.haveAccount;
            loginLink.textContent = data.login;
        });
