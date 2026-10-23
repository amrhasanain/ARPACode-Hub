/* ===== نجوم بثلاث طبقات عمق (parallax) ===== */
  function starLayer(id, count, minR, maxR, speed, brightness) {
    const c = document.getElementById(id), ctx = c.getContext('2d');
    let stars = [], w, h;
    function resize() {
      w = c.width = innerWidth; h = c.height = innerHeight;
      stars = Array.from({ length: Math.floor((w * h) / count) }, () => ({
        x: Math.random() * w, y: Math.random() * h,
        r: minR + Math.random() * (maxR - minR),
        p: Math.random() * Math.PI * 2,
        s: 0.006 + Math.random() * speed,
        hue: Math.random() < 0.12
          ? (Math.random() < 0.5 ? '186,230,253' : '253,230,138')
          : (Math.random() < 0.5 ? '255,255,255' : '226,232,240'),
        b: brightness
      }));
    }
    function draw() {
      ctx.clearRect(0, 0, w, h);
      for (const st of stars) {
        st.p += st.s;
        const a = (st.b[0] + Math.abs(Math.sin(st.p)) * st.b[1]);
        ctx.beginPath();
        ctx.arc(st.x, st.y, st.r, 0, 7);
        ctx.fillStyle = 'rgba(' + st.hue + ',' + a.toFixed(2) + ')';
        ctx.fill();
      }
      requestAnimationFrame(draw);
    }
    addEventListener('resize', resize);
    resize(); draw();
    return { el: c, get stars() { return stars; }, redraw() { ctx.clearRect(0,0,w,h); } };
  }
  // بعيد: كثير وصغير وخافت — قريب: قليل وكبير وساطع
  starLayer('starsFar', 9000, 0.25, 0.7, 0.008, [0.18, 0.35]);
  starLayer('starsMid', 22000, 0.5, 1.1, 0.014, [0.3, 0.5]);
  starLayer('starsNear', 90000, 0.9, 1.8, 0.02, [0.45, 0.55]);

  /* ===== الشهب ===== */
  (function () {
    const c = document.getElementById('meteors'), ctx = c.getContext('2d');
    let meteors = [];
    function resize() { c.width = innerWidth; c.height = innerHeight; }
    addEventListener('resize', resize); resize();
    function spawn() {
      meteors.push({
        x: Math.random() * c.width * 0.8 + c.width * 0.2,
        y: -20, len: 100 + Math.random() * 110,
        sp: 5 + Math.random() * 5, life: 1
      });
      setTimeout(spawn, 1800 + Math.random() * 3400);
    }
    function draw() {
      ctx.clearRect(0, 0, c.width, c.height);
      meteors = meteors.filter(m => m.life > 0);
      for (const m of meteors) {
        m.x -= m.sp; m.y += m.sp * 0.55; m.life -= 0.007;
        const g = ctx.createLinearGradient(m.x, m.y, m.x + m.len, m.y - m.len * 0.55);
        g.addColorStop(0, 'rgba(255,255,255,' + Math.max(0, m.life).toFixed(2) + ')');
        g.addColorStop(1, 'rgba(255,255,255,0)');
        ctx.strokeStyle = g; ctx.lineWidth = 1.6;
        ctx.beginPath(); ctx.moveTo(m.x, m.y); ctx.lineTo(m.x + m.len, m.y - m.len * 0.55); ctx.stroke();
      }
      requestAnimationFrame(draw);
    }
    spawn(); draw();
  })();

  /* ===== غبار فضائي قريب يطفو أمامك (إحساس العمق) ===== */
  (function () {
    const c = document.getElementById('dust'), ctx = c.getContext('2d');
    let w, h, parts = [];
    function resize() {
      w = c.width = innerWidth; h = c.height = innerHeight;
      parts = Array.from({ length: 40 }, () => ({
        x: Math.random() * w, y: Math.random() * h,
        r: 1 + Math.random() * 2.4,
        vx: (Math.random() - 0.5) * 0.25,
        vy: (Math.random() - 0.5) * 0.18,
        a: 0.1 + Math.random() * 0.35,
        p: Math.random() * Math.PI * 2
      }));
    }
    function draw() {
      ctx.clearRect(0, 0, w, h);
      for (const d of parts) {
        d.x += d.vx; d.y += d.vy; d.p += 0.02;
        if (d.x < -10) d.x = w + 10; if (d.x > w + 10) d.x = -10;
        if (d.y < -10) d.y = h + 10; if (d.y > h + 10) d.y = -10;
        const a = d.a * (0.6 + Math.sin(d.p) * 0.4);
        ctx.beginPath();
        ctx.arc(d.x, d.y, d.r, 0, 7);
        ctx.fillStyle = 'rgba(203,213,225,' + a.toFixed(2) + ')';
        ctx.fill();
      }
      requestAnimationFrame(draw);
    }
    addEventListener('resize', resize);
    resize(); draw();
  })();

  /* ===== Parallax مع حركة الماوس — كأنك بتحرك رأسك ===== */
  (function () {
    const items = document.querySelectorAll('[data-depth]');
    let tx = 0, ty = 0, cx = 0, cy = 0;
    addEventListener('mousemove', e => {
      tx = (e.clientX / innerWidth - 0.5);
      ty = (e.clientY / innerHeight - 0.5);
    });
    function tick() {
      cx += (tx - cx) * 0.04;
      cy += (ty - cy) * 0.04;
      for (const el of items) {
        const d = parseFloat(el.dataset.depth);
        el.style.translate = (cx * -d * 900) + 'px ' + (cy * -d * 900) + 'px';
      }
      requestAnimationFrame(tick);
    }
    tick();
  })();

  /* ===== تبديل اللغة ===== */
  const langToggleBtn = document.getElementById('langToggle');
  const langBtnText = document.getElementById('langBtnText');
  const heroTitle = document.getElementById('heroTitle');
  const loginBtn = document.getElementById('loginBtn');
  const signinBtn = document.getElementById('signinBtn');
  const langLabel = document.getElementById('langLabel');

  const translations = {
    ar: {
      dir: 'rtl', lang: 'ar', btnText: 'English',
      title: 'موقع تقدر تتعلم من خلاله البرمجة بالتطبيق الفعلي',
      login: 'تسجيل الدخول', signin: 'حساب جديد', langLabel: 'اللغة الأساسية:'
    },
    en: {
      dir: 'ltr', lang: 'en', btnText: 'عربي',
      title: 'A platform to learn programming through hands-on practice',
      login: 'Login', signin: 'Sign Up', langLabel: 'Primary Language:'
    }
  };

  let currentLang = 'ar';
  langToggleBtn.addEventListener('click', () => {
    currentLang = currentLang === 'ar' ? 'en' : 'ar';
    const d = translations[currentLang];
    document.documentElement.setAttribute('dir', d.dir);
    document.documentElement.setAttribute('lang', d.lang);
    langBtnText.textContent = d.btnText;
    heroTitle.textContent = d.title;
    loginBtn.textContent = d.login;
    signinBtn.textContent = d.signin;
    langLabel.textContent = d.langLabel;
  });
