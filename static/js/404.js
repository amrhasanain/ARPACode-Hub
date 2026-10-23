(() => {
      const reduceMotion = matchMedia(
        "(prefers-reduced-motion: reduce)"
      ).matches;

      const starsCanvas = document.querySelector("#stars");
      const meteorCanvas = document.querySelector("#meteors");
      const starsCtx = starsCanvas.getContext("2d");
      const meteorCtx = meteorCanvas.getContext("2d");

      let width = 0;
      let height = 0;
      let stars = [];
      let meteors = [];
      let frame = 0;
      let lastMeteor = 0;

      const dpr = () => Math.min(devicePixelRatio || 1, 2);

      function resize() {
        width = innerWidth;
        height = innerHeight;

        for (const canvas of [starsCanvas, meteorCanvas]) {
          canvas.width = Math.round(width * dpr());
          canvas.height = Math.round(height * dpr());
          canvas.style.width = `${width}px`;
          canvas.style.height = `${height}px`;
        }

        starsCtx.setTransform(dpr(), 0, 0, dpr(), 0, 0);
        meteorCtx.setTransform(dpr(), 0, 0, dpr(), 0, 0);

        stars = Array.from(
          {
            length: Math.min(
              240,
              Math.floor((width * height) / 5200)
            )
          },
          () => ({
            x: Math.random() * width,
            y: Math.random() * height,
            radius: .35 + Math.random() * 1.2,
            phase: Math.random() * Math.PI * 2,
            speed: .008 + Math.random() * .018,
            color: Math.random() < .15
              ? "125,211,252"
              : "226,232,240"
          })
        );
      }

      function draw(time = 0) {
        starsCtx.clearRect(0, 0, width, height);

        for (const star of stars) {
          star.phase += star.speed;

          starsCtx.beginPath();
          starsCtx.arc(
            star.x,
            star.y,
            star.radius,
            0,
            Math.PI * 2
          );

          starsCtx.fillStyle =
            `rgba(${star.color},${.28 + Math.abs(Math.sin(star.phase)) * .62})`;

          starsCtx.fill();
        }

        if (
          !reduceMotion &&
          time - lastMeteor > 2600 + Math.random() * 3000
        ) {
          meteors.push({
            x: width * (.55 + Math.random() * .45),
            y: -10,
            length: 70 + Math.random() * 90,
            life: 1,
            speed: 5 + Math.random() * 3
          });

          lastMeteor = time;
        }

        meteorCtx.clearRect(0, 0, width, height);

        meteors = meteors.filter(
          meteor => meteor.life > 0 && meteor.y < height + 100
        );

        for (const meteor of meteors) {
          meteor.x -= meteor.speed;
          meteor.y += meteor.speed * .58;
          meteor.life -= .018;

          const gradient = meteorCtx.createLinearGradient(
            meteor.x,
            meteor.y,
            meteor.x + meteor.length,
            meteor.y - meteor.length * .58
          );

          gradient.addColorStop(
            0,
            `rgba(255,255,255,${Math.max(0, meteor.life)})`
          );

          gradient.addColorStop(1, "rgba(255,255,255,0)");

          meteorCtx.strokeStyle = gradient;
          meteorCtx.lineWidth = 1.5;
          meteorCtx.beginPath();
          meteorCtx.moveTo(meteor.x, meteor.y);
          meteorCtx.lineTo(
            meteor.x + meteor.length,
            meteor.y - meteor.length * .58
          );
          meteorCtx.stroke();
        }

        if (!reduceMotion) {
          frame = requestAnimationFrame(draw);
        }
      }

      addEventListener("resize", resize, { passive: true });
      resize();
      draw();

      document.addEventListener("visibilitychange", () => {
        if (document.hidden) {
          cancelAnimationFrame(frame);
        } else if (!reduceMotion) {
          frame = requestAnimationFrame(draw);
        }
      });
    })();
