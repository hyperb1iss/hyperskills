/* github-wrapped player. Story navigation, fact binding, and still export. No dependencies.
 *
 *   window.wrapped.facts      everything under "facts" in the embedded data
 *   window.wrapped.get(path)  resolve "totals.commits", "profile.login", "story.any.key"
 *   window.wrapped.onCard(id, fn)  run fn(card, wrapped) each time that card is shown;
 *                                  "cover" is the cover card, "*" is every card
 *   window.wrapped.still      true in card exports and under reduced motion: draw the final frame
 *
 * URL forms: #card-id or #3 opens on a card; ?export=card-id, ?export=3 or ?export=cover,
 * with &scale=0.5 for a half-size image,
 * renders one card with no chrome, for screenshots.
 */
(() => {
  const root = document.documentElement;
  const data = JSON.parse(document.getElementById("gw-facts").textContent);
  const space = Object.assign({}, data.facts, { profile: data.profile, meta: data.meta, story: data.story || {} });
  const query = new URLSearchParams(location.search);
  const exportTarget = query.get("export");
  const exporting = exportTarget !== null;
  const still = exporting || matchMedia("(prefers-reduced-motion: reduce)").matches;
  const hooks = [];
  const MONTHS = "January February March April May June July August September October November December".split(" ");

  const get = (path) => path.split(".").reduce((value, key) => (value == null ? undefined : value[key]), space);

  const formats = {
    int: (v) => Math.round(v).toLocaleString("en-US"),
    compact: (v) => new Intl.NumberFormat("en-US", { notation: "compact", maximumFractionDigits: 1 }).format(v),
    percent: (v) => `${Math.round(v * 100)}%`,
    fixed1: (v) => (Math.round(v * 10) / 10).toLocaleString("en-US"),
    hour: (v) => `${v % 12 || 12} ${v < 12 ? "a.m." : "p.m."}`,
    time: (v) => {
      const [hour, minute] = String(v).slice(11, 16).split(":");
      return `${hour % 12 || 12}:${minute} ${hour < 12 ? "a.m." : "p.m."}`;
    },
    date: (v) => `${MONTHS[+String(v).slice(5, 7) - 1]} ${+String(v).slice(8, 10)}`,
    month: (v) => MONTHS[+String(v).slice(5, 7) - 1],
    text: (v) => String(v),
  };
  const named = (card) => (card.hasAttribute("data-cover") ? "cover" : card.id);
  const run = (card) => {
    for (const [id, fn] of hooks) if (id === named(card) || id === "*") fn(card, api);
  };
  const format = (value, name) => (formats[name] || (typeof value === "number" ? formats.int : formats.text))(value);
  const COUNTED = new Set(["int", "compact", "percent", "fixed1"]);

  function bind(card) {
    for (const node of card.querySelectorAll("[data-fact]")) {
      const value = get(node.dataset.fact);
      const name = node.dataset.format || (typeof value === "number" ? "int" : "text");
      if (value == null) continue;
      const counts = typeof value === "number" && COUNTED.has(name) && !still && !("static" in node.dataset);
      if (!counts) {
        node.textContent = format(value, name);
        continue;
      }
      const began = performance.now();
      const length = 1100;
      const tick = (now) => {
        const t = Math.min(1, (now - began) / length);
        node.textContent = format(value * (1 - Math.pow(1 - t, 4)), name);
        if (t < 1 && card.classList.contains("is-active")) requestAnimationFrame(tick);
        else node.textContent = format(value, name);
      };
      requestAnimationFrame(tick);
    }
    for (const node of card.querySelectorAll("[data-fact-src]")) {
      const value = get(node.dataset.factSrc);
      if (value) node.src = value;
    }
  }

  let story, cards, bars, index = -1;

  function show(next) {
    next = Math.max(0, Math.min(cards.length - 1, next));
    const forward = next >= index;
    cards.forEach((card, i) => {
      card.classList.toggle("is-active", i === next);
      card.setAttribute("aria-hidden", i === next ? "false" : "true");
    });
    index = next;
    const card = cards[index];
    card.dataset.enter = forward ? "forward" : "back";
    const seconds = Number(card.dataset.seconds || story.dataset.seconds || 6);
    story.style.setProperty("--gw-seconds", `${seconds}s`);
    bars.forEach((bar, i) => {
      bar.classList.remove("is-now", "is-done");
      void bar.offsetWidth; // restart the fill animation
      if (i < index) bar.classList.add("is-done");
      if (i === index) bar.classList.add("is-now");
    });
    bind(card);
    run(card);
    if (!exporting && card.id) history.replaceState(null, "", `#${card.id}`);
  }

  function activate(card) {
    card.classList.add("is-active");
    bind(card);
    run(card);
  }

  function find(target) {
    if (!target) return 0;
    const byId = cards.findIndex((card) => card.id === target);
    if (byId >= 0) return byId;
    const number = Number(target);
    return Number.isInteger(number) && number >= 1 && number <= cards.length ? number - 1 : 0;
  }

  function fit() {
    const cover = story.classList.contains("is-cover");
    const [w, h] = cover ? [1200, 630] : [1080, 1920];
    root.style.setProperty("--gw-scale", Math.min(innerWidth / w, innerHeight / h));
  }

  function toast(message) {
    const note = document.createElement("div");
    note.className = "gw-toast";
    note.textContent = message;
    story.append(note);
    setTimeout(() => note.remove(), 1600);
  }

  async function share() {
    const url = location.href;
    const title = document.title;
    try {
      // Hosted next to its exported cards, the page shares the card image itself.
      const name = `${String(index + 1).padStart(2, "0")}-${cards[index].id}.png`;
      const response = location.protocol.startsWith("http") ? await fetch(`cards/${name}`) : null;
      if (response && response.ok && navigator.canShare) {
        const file = new File([await response.blob()], name, { type: "image/png" });
        if (navigator.canShare({ files: [file] })) return await navigator.share({ files: [file], title, url });
      }
      if (navigator.share) return await navigator.share({ title, url });
      await navigator.clipboard.writeText(url);
      toast("link copied");
    } catch (error) {
      if (error && error.name !== "AbortError") toast("copy the address bar link");
    }
  }

  function controls() {
    const progress = document.createElement("div");
    progress.className = "gw-progress";
    bars = cards.map(() => progress.appendChild(document.createElement("i")));
    progress.addEventListener("animationend", () => {
      if (index < cards.length - 1) show(index + 1);
    });
    const button = document.createElement("button");
    button.className = "gw-share";
    button.setAttribute("aria-label", "Share");
    button.innerHTML =
      '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 15V3"/><path d="M7 8l5-5 5 5"/><path d="M5 13v6a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2v-6"/></svg>';
    button.addEventListener("click", share);
    story.append(progress, button);

    let down = null;
    let hold = 0;
    const inert = (target) => target.closest("a, button, input, [data-no-nav]");
    story.addEventListener("pointerdown", (event) => {
      if (inert(event.target)) return;
      down = { x: event.clientX, y: event.clientY, held: false };
      hold = setTimeout(() => {
        down.held = true;
        story.classList.add("is-paused");
      }, 260);
    });
    const release = (event) => {
      clearTimeout(hold);
      if (!down) return;
      const { x, held } = down;
      down = null;
      if (held) return story.classList.remove("is-paused");
      if (event.type !== "pointerup") return;
      const dx = event.clientX - x;
      const box = story.getBoundingClientRect();
      if (Math.abs(dx) > 48) show(index + (dx < 0 ? 1 : -1));
      else show(index + ((event.clientX - box.left) / box.width < 0.3 ? -1 : 1));
    };
    // Listen on the window: a hold released outside the stage must still resume.
    addEventListener("pointerup", release);
    addEventListener("pointercancel", release);
    addEventListener("keydown", (event) => {
      // A focused link or button keeps its own Enter and Space.
      if (event.target.closest && inert(event.target)) return;
      if (event.key === "ArrowRight" || event.key === "Enter") show(index + 1);
      else if (event.key === "ArrowLeft") show(index - 1);
      else if (event.key === " ") story.classList.toggle("is-paused");
      else return;
      event.preventDefault();
    });
  }

  const api = (window.wrapped = {
    facts: data.facts,
    profile: data.profile,
    meta: data.meta,
    story: data.story || {},
    get,
    format,
    still,
    exporting,
    onCard: (id, fn) => hooks.push([id, fn]),
    go: (target) => show(find(String(target))),
  });

  addEventListener("DOMContentLoaded", () => {
    story = document.querySelector(".story");
    cards = [...story.querySelectorAll(":scope > .card:not([data-cover])")];
    story.setAttribute("role", "region");
    story.setAttribute("aria-roledescription", "story");
    if (still) root.classList.add("gw-still");
    if (exporting) {
      root.classList.add("gw-export");
      if (exportTarget === "cover") {
        story.classList.add("is-cover");
        activate(story.querySelector(":scope > .card[data-cover]"));
      } else {
        activate(cards[find(exportTarget)]);
      }
      // The exporter states the scale. Measuring the window here is wrong in a browser whose
      // headless viewport is shorter than the screenshot it then takes: the card comes out framed.
      root.style.setProperty("--gw-scale", Number(query.get("scale")) || 1);
      return;
    }
    controls();
    fit();
    addEventListener("resize", fit);
    const fromHash = () => find(decodeURIComponent(location.hash.slice(1)));
    addEventListener("hashchange", () => {
      if (fromHash() !== index) show(fromHash());
    });
    show(fromHash());
  });
})();
