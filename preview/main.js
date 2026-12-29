/* AIRTRIX WEBSITE: small behaviours only.
   1. Opens and closes the menu on phones.
   2. Sends the "Partner with us" form without leaving the page. */

// ---------- 1. Phone menu ----------
const menuButton = document.querySelector(".menu-btn");
const menu = document.querySelector(".site-nav");

function setMenu(open) {
  menu.classList.toggle("open", open);
  menuButton.setAttribute("aria-expanded", String(open));
  menuButton.textContent = open ? "Close" : "Menu";
}

menuButton.addEventListener("click", () => setMenu(!menu.classList.contains("open")));
menu.addEventListener("click", (event) => { if (event.target.closest("a")) setMenu(false); });
document.addEventListener("keydown", (event) => {
  if (event.key === "Escape" && menu.classList.contains("open")) {
    setMenu(false);
    menuButton.focus();
  }
});

// ---------- 2. Contact form ----------
const form = document.querySelector("#partner-form");

if (form) {
  const status = form.querySelector(".form-status");
  const button = form.querySelector("button");

  form.addEventListener("submit", async (event) => {
    event.preventDefault();

    // Preview only: there is no Netlify here to receive the message.
    status.textContent = "This is a preview, so your message was not sent. The form works on the live site.";
    return;

    button.disabled = true;
    status.textContent = "Sending…";
    try {
      const reply = await fetch(form.action, {
        method: "POST",
        body: new FormData(form),
        headers: { Accept: "application/json" },
      });
      if (!reply.ok) throw new Error("Form service returned " + reply.status);
      form.reset();
      status.textContent = "Message sent. Thank you for contacting AIRTRIX.";
    } catch (error) {
      status.textContent = "Your message could not be sent. Please try again, or use the contact details below.";
    } finally {
      button.disabled = false;
    }
  });
}

// ---------- 3. Holographic star globe behind the page banners ----------
// A slowly turning map of the night sky, drawn in code. The constellations are
// placed at their real positions: the Saptarishi, Orion, Scorpius, Leo, Cassiopeia.
// To switch the effect off, delete everything from here to the end of the file.
document.querySelectorAll(".dawn").forEach(function starGlobe(dawn) {

  const SECONDS_PER_TURN = 150;
  const TILT = 0.41; // Earth's axis, in radians
  const still = matchMedia("(prefers-reduced-motion: reduce)");

  const canvas = document.createElement("canvas");
  canvas.className = "sky";
  dawn.prepend(canvas);
  const ctx = canvas.getContext("2d");

  // Each star is [right ascension in hours, declination in degrees]
  const constellations = [
    [[13.79, 49.3], [13.4, 54.9], [12.9, 56], [12.26, 57], [11.9, 53.7], [11.03, 56.4], [11.06, 61.8], [12.26, 57]],
    [[5.92, 7.4], [5.42, 6.3], [5.53, -0.3], [5.6, -1.2], [5.68, -1.9], [5.92, 7.4]],
    [[5.53, -0.3], [5.24, -8.2], [5.8, -9.7], [5.68, -1.9]],
    [[16.09, -19.8], [16.01, -22.6], [16.49, -26.4], [16.6, -28.2], [16.84, -34.3], [16.86, -38], [16.91, -42.4], [17.2, -43.2], [17.62, -43], [17.79, -40.1], [17.71, -39], [17.56, -37.1]],
    [[16.01, -22.6], [15.98, -26.1]],
    [[10.28, 23.4], [10.33, 19.8], [10.12, 16.8], [10.14, 12], [11.24, 15.4], [11.82, 14.6], [11.24, 20.5], [10.33, 19.8]],
    [[0.15, 59.2], [0.68, 56.5], [0.95, 60.7], [1.43, 60.2], [1.91, 63.7]],
  ].map((group) => group.map(([h, d]) => point((h * Math.PI) / 12, (d * Math.PI) / 180)));

  function point(lon, lat) {
    return [-Math.cos(lat) * Math.sin(lon), Math.sin(lat), Math.cos(lat) * Math.cos(lon)];
  }
  function line(steps, at) {
    return Array.from({ length: steps + 1 }, (_, i) => at(i / steps));
  }

  const full = Math.PI * 2;
  const grid = [];
  for (let m = 0; m < 12; m++) grid.push(line(30, (t) => point((m * full) / 12, (t - 0.5) * Math.PI * 0.89)));
  for (const lat of [-60, -30, 30, 60]) grid.push(line(60, (t) => point(t * full, (lat * Math.PI) / 180)));
  const equator = line(72, (t) => point(t * full, 0));
  const ecliptic = line(72, (t) => point(t * full, Math.asin(Math.sin(TILT) * Math.sin(t * full))));

  // Faint background stars, in the same place on every visit
  let seed = 7;
  const random = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
  const stars = Array.from({ length: 170 }, () => ({ x: random(), y: random(), size: 0.4 + random() ** 3 * 1.1, phase: random() * full }));

  let w, h, cx, cy, radius;
  function resize() {
    const scale = Math.min(devicePixelRatio || 1, 2);
    const css = getComputedStyle(dawn);
    w = dawn.clientWidth;
    h = dawn.clientHeight;
    canvas.width = w * scale;
    canvas.height = h * scale;
    ctx.setTransform(scale, 0, 0, scale, 0, 0);
    cx = (w * parseFloat(css.getPropertyValue("--x"))) / 100;
    cy = (h * parseFloat(css.getPropertyValue("--y"))) / 100;
    radius = Math.min(h * 0.58, w * 0.6);
  }

  function draw(seconds) {
    const turn = (seconds / SECONDS_PER_TURN) * full + 3.4;
    const sin = Math.sin(turn), cos = Math.cos(turn);
    const tiltSin = Math.sin(TILT), tiltCos = Math.cos(TILT);
    const sweep = 1.4 - ((seconds % 11) / 11) * 2.8; // band of light moving down the globe

    const place = ([x, y, z]) => {
      const x1 = x * cos + z * sin, z1 = z * cos - x * sin;
      const x2 = x1 * tiltCos - y * tiltSin, y2 = x1 * tiltSin + y * tiltCos;
      const y3 = y2 * 0.96 - z1 * 0.28, z3 = z1 * 0.96 + y2 * 0.28;
      return [cx + x2 * radius, cy - y3 * radius, z3, y3];
    };
    const trace = (points, rgb, strength, width) => {
      ctx.lineWidth = width;
      let a = place(points[0]);
      for (let i = 1; i < points.length; i++) {
        const b = place(points[i]);
        if (a[1] < h || b[1] < h) {
          const glow = Math.max(0, 1 - Math.abs(b[3] - sweep) * 5);
          const alpha = strength * (b[2] > 0 ? 1 : 0.35) * (1 + glow * 1.3);
          ctx.strokeStyle = `rgb(${rgb} / ${alpha.toFixed(3)})`;
          ctx.beginPath();
          ctx.moveTo(a[0], a[1]);
          ctx.lineTo(b[0], b[1]);
          ctx.stroke();
        }
        a = b;
      }
    };

    ctx.clearRect(0, 0, w, h);
    ctx.globalCompositeOperation = "lighter";

    for (const s of stars) {
      ctx.fillStyle = `rgb(232 238 245 / ${(0.4 + 0.2 * Math.sin(seconds * 0.7 + s.phase)).toFixed(3)})`;
      ctx.beginPath();
      ctx.arc(s.x * w, s.y * h, s.size, 0, full);
      ctx.fill();
    }

    // Soft edge of the globe
    const halo = ctx.createRadialGradient(cx, cy, radius * 0.72, cx, cy, radius * 1.08);
    halo.addColorStop(0, "rgb(60 130 255 / 0)");
    halo.addColorStop(0.77, "rgb(60 130 255 / .2)");
    halo.addColorStop(0.79, "rgb(60 130 255 / .08)");
    halo.addColorStop(1, "rgb(60 130 255 / 0)");
    ctx.fillStyle = halo;
    ctx.fillRect(0, 0, w, h);

    for (const g of grid) trace(g, "84 146 255", 0.2, 1);
    trace(equator, "240 60 60", 0.42, 1.2);
    trace(ecliptic, "255 201 31", 0.5, 1.2);

    for (const group of constellations) {
      trace(group, "214 230 255", 0.5, 1);
      for (const star of group) {
        const [x, y, z] = place(star);
        ctx.fillStyle = `rgb(255 248 230 / ${z > 0 ? 0.95 : 0.3})`;
        ctx.beginPath();
        ctx.arc(x, y, z > 0 ? 2 : 1.3, 0, full);
        ctx.fill();
      }
    }
  }

  // About 30 frames a second, and only while the banner is on screen
  let visible = false, frame = 0, last = 0;
  function loop(now) {
    frame = requestAnimationFrame(loop);
    if (now - last < 31) return;
    last = now;
    draw(now / 1000);
  }
  function update() {
    cancelAnimationFrame(frame);
    if (still.matches) draw(0);
    else if (visible) frame = requestAnimationFrame(loop);
  }

  new ResizeObserver(() => { resize(); draw(still.matches ? 0 : performance.now() / 1000); }).observe(dawn);
  new IntersectionObserver(([entry]) => { visible = entry.isIntersecting; update(); }).observe(dawn);
  still.addEventListener("change", update);
});

// ---------- Preview only: show one page at a time ----------
{
  const pages = [...document.querySelectorAll("main[data-page]")];
  const show = () => {
    const want = location.hash.slice(1); if (want === "main") return;
    const target = want && document.getElementById(want), page = pages.find((p) => p.dataset.page === want) || (target && target.closest("main")) || pages[0];
    pages.forEach((p) => { p.hidden = p !== page; });
    document.querySelectorAll(".site-nav a:not(.btn)").forEach((a) => a.hash === "#" + page.dataset.page ? a.setAttribute("aria-current", "page") : a.removeAttribute("aria-current"));
    target ? target.scrollIntoView({ behavior: "instant" }) : scrollTo({ top: 0, behavior: "instant" });
  };
  addEventListener("hashchange", show); show();
}
