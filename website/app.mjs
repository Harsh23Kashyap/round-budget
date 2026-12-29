import { evaluate } from "./domain.mjs";
const el = (id) => document.getElementById(id),
  names = {
    candidate: "Calibrated planner",
    tuned_simple: "Tuned simple family",
    uniform: "Balanced",
    sampling_oracle: "Sampling-only oracle",
    approximate_oracle: "Full-error oracle",
    manual: "Your schedule",
  },
  methods = [
    "candidate",
    "tuned_simple",
    "uniform",
    "sampling_oracle",
    "approximate_oracle",
  ];
const sessionValues = new Map();
const storage = {
  get(k) {
    if (sessionValues.has(k)) return sessionValues.get(k);
    try {
      return localStorage.getItem(k) || "";
    } catch {
      return "";
    }
  },
  set(k, v) {
    sessionValues.set(k, v);
    try {
      localStorage.setItem(k, v);
      return true;
    } catch {
      return false;
    }
  },
};
function available(ready) {
  document
    .querySelectorAll("#desk button,#desk input,#desk select")
    .forEach((node) => (node.disabled = !ready));
}
function contentWidth(node) {
  const style = getComputedStyle(node);
  return Math.max(
    200,
    Math.floor(
      node.getBoundingClientRect().width -
        parseFloat(style.paddingLeft) -
        parseFloat(style.paddingRight) -
        parseFloat(style.borderLeftWidth) -
        parseFloat(style.borderRightWidth),
    ),
  );
}

let data,
  caseId = "C01",
  rounds = 3,
  size = 256,
  policy = "candidate",
  manual = [],
  phase = 0,
  timer = null,
  request = 0,
  noteContext;
const key = (name) =>
  ["candidate", "tuned_simple"].includes(name) ? name + "_" + size : name;
const saved = (name, k = rounds) =>
  data.result.rows.find((r) => r.policy === key(name) && r.rounds === k);
const current = () =>
  policy === "manual" ? evaluate(data, manual) : saved(policy);
const noteKey = () => `round-budget-${caseId}-${rounds}-${size}`;
const say = (text) => {
  el("status").textContent = text;
};
function stop() {
  clearInterval(timer);
  timer = null;
  el("play").textContent = "Play rounds";
  el("play").setAttribute("aria-pressed", "false");
  el("play").hidden = matchMedia("(prefers-reduced-motion: reduce)").matches;
}
function svg(tag, attrs, text) {
  const n = document.createElementNS("http://www.w3.org/2000/svg", tag);
  for (const [k, v] of Object.entries(attrs)) n.setAttribute(k, String(v));
  if (text !== undefined) n.textContent = text;
  return n;
}
function tr(values) {
  const row = document.createElement("tr");
  values.forEach((v, i) => {
    const c = document.createElement(i ? "td" : "th");
    if (!i) c.scope = "row";
    c.textContent = String(v);
    row.append(c);
  });
  return row;
}
function drawPhase() {
  if (!data) return;
  const schedule = current().schedule;
  el("positions").replaceChildren();
  let position = 1;
  schedule.forEach((count, r) => {
    for (let i = 0; i < count; i++) {
      const n = document.createElement("div");
      n.className = "position" + (r < phase ? " revealed" : "");
      n.textContent = String(position++);
      const s = document.createElement("small");
      s.textContent = "R" + (r + 1);
      n.append(s);
      el("positions").append(n);
    }
  });
  el("positions").setAttribute(
    "aria-label",
    "Schedule " +
      schedule.join(", ") +
      ". " +
      phase +
      " of " +
      rounds +
      " illustrative rounds shown.",
  );
  el("phase").textContent =
    phase === 0
      ? "No positions revealed yet."
      : phase +
        " of " +
        rounds +
        " rounds illustrated; " +
        schedule.slice(0, phase).reduce((s, n) => s + n, 0) +
        " positions revealed.";
  el("step").textContent =
    phase === rounds ? "Reset illustration" : "Next round";
}
function render() {
  if (!data) return;
  const r = current();
  el("schedule-name").textContent =
    r.schedule.join(" · ") + " / " + names[policy];
  el("total").textContent = r.expected_approximate_kl.toFixed(5);
  el("sampling").textContent = r.sampling_kl.toFixed(5);
  el("conditional").textContent = r.conditional_error.toFixed(5);
  el("knowledge").textContent =
    "Nats, lower is better. Knowledge: " + r.knowledge + ".";
  el("manual").value = r.schedule.join(", ");
  el("manual").removeAttribute("aria-invalid");
  el("case-description").textContent =
    data.input.family +
    " distribution / " +
    data.input.oracle_profile +
    " conditional-error profile. Authored six-bit case.";
  const cache = data.cache.find((x) => x.sample_size === size);
  el("cost").textContent =
    size +
    " observations × 63 masks = " +
    (size * 63).toLocaleString("en-US") +
    " nominal vector evaluations; " +
    cache.distinct_conditioning_contexts +
    " distinct saved conditioning contexts after caching.";
  document
    .querySelectorAll("[data-k]")
    .forEach((b) =>
      b.setAttribute("aria-pressed", String(Number(b.dataset.k) === rounds)),
    );
  document
    .querySelectorAll("[data-size]")
    .forEach((b) =>
      b.setAttribute("aria-pressed", String(Number(b.dataset.size) === size)),
    );
  el("policy").value = policy;
  el("comparison-rows").replaceChildren(
    ...methods.map((name, i) => {
      const x = saved(name);
      return tr([
        String.fromCharCode(65 + i) + " " + names[name],
        x.schedule.join(" / "),
        x.expected_approximate_kl.toFixed(5),
      ]);
    }),
  );
  el("table-caption").textContent =
    rounds +
    " online rounds; " +
    size +
    " shared calibration observations for A and B. Units: nats.";
  const plot = el("bars"),
    width = contentWidth(plot.parentElement),
    left = 42,
    right = width - 25,
    span = right - left;
  plot.setAttribute("viewBox", `0 0 ${width} 320`);
  plot.style.width = width + "px";
  for (const child of [...plot.children])
    if (!["title", "desc"].includes(child.tagName)) child.remove();
  const maximum =
    Math.max(...methods.map((n) => saved(n).expected_approximate_kl), 0.001) *
    1.08;
  for (const value of [0, maximum / 2, maximum]) {
    const x = left + (span * value) / maximum;
    plot.append(
      svg("line", { x1: x, x2: x, y1: 15, y2: 260, class: "axis" }),
      svg("text", { x, y: 300, "text-anchor": "middle" }, value.toFixed(3)),
    );
  }
  methods.forEach((name, i) => {
    const x = saved(name),
      y = 30 + i * 46;
    plot.append(
      svg("text", { x: 10, y: y + 18 }, String.fromCharCode(65 + i)),
      svg("rect", {
        x: left,
        y,
        width: (span * x.sampling_kl) / maximum,
        height: 25,
        class: "sampling-bar",
      }),
      svg("rect", {
        x: left + (span * x.sampling_kl) / maximum,
        y,
        width: (span * x.conditional_error) / maximum,
        height: 25,
        class: "conditional-bar",
      }),
    );
  });
  const all = [];
  for (const k of [2, 3, 4])
    for (const name of methods) {
      const x = saved(name, k);
      all.push(
        tr([
          k,
          names[name],
          x.schedule.join(" / "),
          x.sampling_kl.toFixed(5),
          x.conditional_error.toFixed(5),
          x.expected_approximate_kl.toFixed(5),
        ]),
      );
    }
  el("all-rows").replaceChildren(...all);
  el("profile").textContent =
    "Oracle fair-coin mixing by visible count 0–5: " +
    data.input.oracle_uniform_mix.map((x) => x.toFixed(4)).join(", ") +
    ". Joint entropy " +
    data.result.entropy.toFixed(5) +
    " nats. This is controlled mathematical misspecification.";
  el("case-source").href = "data/" + caseId + ".json";
  el("note-preview").textContent =
    storage.get(noteKey()) ||
    "No review note saved for this case, round budget and calibration size.";
  drawPhase();
}
async function load() {
  stop();
  data = null;
  available(false);
  phase = 0;
  const ticket = ++request;
  el("desk").hidden = true;
  el("retry").hidden = true;
  el("loading").textContent = "Loading checked case " + caseId + "…";
  try {
    const response = await fetch("data/" + caseId + ".json");
    if (!response.ok) throw Error("HTTP " + response.status);
    const next = await response.json();
    if (ticket !== request) return;
    if (
      next.input.id !== caseId ||
      next.result.rows.length !== 21 ||
      next.input.probabilities.length !== 64 ||
      !next.result.rows.every((r) => Number.isFinite(r.expected_approximate_kl))
    )
      throw Error("Case shape mismatch");
    data = next;
    if (policy === "manual") policy = "candidate";
    el("desk").hidden = false;
    available(true);
    render();
    el("loading").textContent =
      caseId +
      " · saved results checked by explicit sampler enumeration and reproduced in a fresh collection.";
  } catch (error) {
    if (ticket !== request) return;
    data = null;
    available(false);
    el("desk").hidden = true;
    el("loading").textContent =
      "Case unavailable (" +
      error.message +
      "). Calculator and exports are unavailable; study notes remain readable.";
    el("retry").hidden = false;
  }
}
for (let i = 1; i <= 32; i++) {
  const o = document.createElement("option");
  o.value = "C" + String(i).padStart(2, "0");
  o.textContent =
    o.value +
    " · " +
    ["product", "mixture", "chain", "parity"][Math.floor((i - 1) / 8)];
  el("case").append(o);
}
const customOption = document.createElement("option");
customOption.value = "manual";
customOption.textContent = "Your schedule (calculated)";
customOption.disabled = true;
el("policy").append(customOption);
el("case").onchange = () => {
  caseId = el("case").value;
  load();
};
el("retry").onclick = load;
el("policy").onchange = () => {
  stop();
  phase = 0;
  policy = el("policy").value;
  render();
  say("Saved schedule loaded; its scientific result is unchanged.");
};
document.querySelectorAll("[data-k]").forEach(
  (b) =>
    (b.onclick = () => {
      stop();
      phase = 0;
      rounds = Number(b.dataset.k);
      if (policy === "manual") policy = "candidate";
      render();
      say("Online round budget changed.");
    }),
);
document.querySelectorAll("[data-size]").forEach(
  (b) =>
    (b.onclick = () => {
      stop();
      phase = 0;
      size = Number(b.dataset.size);
      if (policy === "manual") policy = "candidate";
      render();
      say("Calibration size changed for both calibrated methods.");
    }),
);
el("manual-form").onsubmit = (event) => {
  event.preventDefault();
  if (!data) return;
  stop();
  try {
    const values = el("manual")
      .value.trim()
      .split(/[,\s]+/)
      .map(Number);
    if (values.length !== rounds)
      throw Error("Use exactly " + rounds + " blocks for this round budget.");
    evaluate(data, values);
    manual = values;
    policy = "manual";
    phase = 0;
    render();
    say(
      "Your schedule evaluated from the saved population curves. It is not a newly collected experiment.",
    );
  } catch (error) {
    el("manual").setAttribute("aria-invalid", "true");
    say(error.message + " The previous result is still displayed.");
  }
};
el("step").onclick = () => {
  stop();
  phase = phase === rounds ? 0 : phase + 1;
  drawPhase();
};
el("play").onclick = () => {
  if (timer) {
    stop();
    return;
  }
  if (matchMedia("(prefers-reduced-motion: reduce)").matches) {
    say("Reduced motion is active. Use Next round for static stepping.");
    return;
  }
  phase = 0;
  drawPhase();
  el("play").textContent = "Stop rounds";
  el("play").setAttribute("aria-pressed", "true");
  timer = setInterval(() => {
    phase++;
    drawPhase();
    if (phase === rounds) {
      stop();
      say("Round illustration complete. No model sample was generated.");
    }
  }, 1000);
};
document.addEventListener("visibilitychange", () => {
  if (document.hidden) stop();
});
new IntersectionObserver((entries) => {
  if (!entries[0].isIntersecting) stop();
}).observe(el("bench"));
matchMedia("(prefers-reduced-motion: reduce)").addEventListener("change", stop);
el("edit").onclick = () => {
  if (!data) return;
  stop();
  noteContext = noteKey();
  el("note-context").textContent =
    caseId + " / " + rounds + " rounds / " + size + " observations";
  el("note").value = storage.get(noteContext);
  el("editor").returnValue = "";
  el("editor").showModal();
};
el("editor").addEventListener("close", () => {
  if (el("editor").returnValue === "save") {
    const ok = storage.set(noteContext, el("note").value);
    render();
    say(
      ok
        ? "Review note saved locally."
        : "Note kept in this tab. Export the receipt before closing or reloading; browser storage is unavailable.",
    );
  }
});
el("export").onclick = () => {
  if (!data) return;
  stop();
  const receipt = {
    study: "Round Budget",
    protocol_commit: "a655203",
    case: caseId,
    rounds,
    calibration_observations: size,
    policy,
    result: current(),
    input: data.input,
    calibration_cache: data.cache.find((x) => x.sample_size === size),
    note: storage.get(noteKey()),
    scope:
      "Authored six-bit expected partition forward KL; zero neural-model calls. Not a latency measurement.",
  };
  const url = URL.createObjectURL(
      new Blob([JSON.stringify(receipt, null, 2) + "\n"], {
        type: "application/json",
      }),
    ),
    a = document.createElement("a");
  a.href = url;
  a.download = "round-budget-" + caseId + "-" + rounds + "r.json";
  a.click();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
  say("Schedule receipt prepared for download.");
};
el("theme").onclick = () => {
  const dark = document.body.dataset.theme !== "dark";
  document.body.dataset.theme = dark ? "dark" : "light";
  el("theme").setAttribute("aria-pressed", String(dark));
  storage.set("round-budget-theme", dark ? "dark" : "light");
};
el("larger").onclick = () => {
  const larger = el("larger").getAttribute("aria-pressed") !== "true";
  el("larger").setAttribute("aria-pressed", String(larger));
  document.documentElement.style.setProperty(
    "--font-scale",
    larger ? "1.2" : "1",
  );
  storage.set("round-budget-larger", String(larger));
};
document.body.dataset.theme = storage.get("round-budget-theme") || "light";
el("theme").setAttribute(
  "aria-pressed",
  String(document.body.dataset.theme === "dark"),
);
const larger = storage.get("round-budget-larger") === "true";
el("larger").setAttribute("aria-pressed", String(larger));
document.documentElement.style.setProperty(
  "--font-scale",
  larger ? "1.2" : "1",
);
load();

new ResizeObserver(() => {
  if (data && !el("desk").hidden) render();
}).observe(el("bars").parentElement);
