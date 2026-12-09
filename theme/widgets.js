// Shared helpers for the interactive figures (Observable JS cells) in the book.
// Import from a chapter with:  import { scrubber, rng } from "../theme/widgets.js"

export const BLUE = "#257de0";
export const ORANGE = "#f47230";
export const MUTED = "#8a8f98";
export const GREEN = "#2a9d6f";

// A play / pause control with a slider. Its value is the current element of
// `values`. Nothing moves until the reader presses Play.
export function scrubber(values, {
  label = "Step",
  delay = 120,
  loop = false,
  initial = 0,
  format = (v) => v,
  play = "▶ Play",       // button text; the Chinese pages pass their own
  pause = "❚❚ Pause",
} = {}) {
  values = Array.from(values);
  const form = document.createElement("form");
  form.className = "book-scrubber";
  form.innerHTML = `
    <button name="b" type="button"></button>
    <label><span class="book-scrubber-label"></span>
      <input name="i" type="range" min="0" max="${values.length - 1}" value="${initial}" step="1">
    </label>
    <output name="o"></output>`;
  form.querySelector(".book-scrubber-label").textContent = label;
  let timer = null;
  const show = () => {
    form.value = values[form.i.valueAsNumber];
    form.o.value = format(form.value, form.i.valueAsNumber);
  };
  const emit = () => form.dispatchEvent(new CustomEvent("input", { bubbles: true }));
  const stop = () => {
    if (timer !== null) clearInterval(timer);
    timer = null;
    form.b.textContent = play;
  };
  const step = () => {
    if (!form.isConnected) return stop();
    if (form.i.valueAsNumber >= values.length - 1) {
      if (!loop) return stop();
      form.i.valueAsNumber = 0;
    } else {
      form.i.valueAsNumber += 1;
    }
    show();
    emit();
  };
  form.b.onclick = () => {
    if (timer !== null) return stop();
    if (form.i.valueAsNumber >= values.length - 1) {
      form.i.valueAsNumber = 0;
      show();
      emit();
    }
    timer = setInterval(step, delay);
    form.b.textContent = pause;
  };
  form.i.oninput = (event) => {
    if (event && event.isTrusted && timer !== null) stop();
    show();
  };
  form.onsubmit = (event) => event.preventDefault();
  stop();
  show();
  return form;
}

// A seeded random number generator, so that an interactive figure shows the
// same draws to every reader. rng(seed) returns an object with uniform(),
// normal(), bernoulli(p), shuffle(array) and choose(n, k).
export function rng(seed = 1) {
  let a = seed >>> 0;
  const uniform = () => {
    a = (a + 0x6d2b79f5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
  const normal = (mean = 0, sd = 1) => {
    const u = 1 - uniform();
    const v = uniform();
    return mean + sd * Math.sqrt(-2 * Math.log(u)) * Math.cos(2 * Math.PI * v);
  };
  const bernoulli = (p) => (uniform() < p ? 1 : 0);
  const shuffle = (array) => {
    const out = Array.from(array);
    for (let i = out.length - 1; i > 0; i--) {
      const j = Math.floor(uniform() * (i + 1));
      [out[i], out[j]] = [out[j], out[i]];
    }
    return out;
  };
  // Indicator vector of length n with exactly k ones, in random order.
  const choose = (n, k) => shuffle(Array.from({ length: n }, (_, i) => (i < k ? 1 : 0)));
  return { uniform, normal, bernoulli, shuffle, choose };
}

export const mean = (xs) => xs.reduce((s, x) => s + x, 0) / xs.length;

export function sd(xs) {
  const m = mean(xs);
  return Math.sqrt(xs.reduce((s, x) => s + (x - m) ** 2, 0) / (xs.length - 1));
}

// Standard normal cumulative distribution function and its inverse.
export function pnorm(z) {
  const t = 1 / (1 + 0.2316419 * Math.abs(z));
  const d = 0.3989422804014327 * Math.exp((-z * z) / 2);
  const p = d * t * (0.31938153 + t * (-0.356563782 + t * (1.781477937 + t * (-1.821255978 + t * 1.330274429))));
  return z > 0 ? 1 - p : p;
}

export function qnorm(p) {
  // Acklam's rational approximation; accurate to about 1e-9.
  const a = [-39.69683028665376, 220.9460984245205, -275.9285104469687, 138.357751867269, -30.66479806614716, 2.506628277459239];
  const b = [-54.47609879822406, 161.5858368580409, -155.6989798598866, 66.80131188771972, -13.28068155288572];
  const c = [-0.007784894002430293, -0.3223964580411365, -2.400758277161838, -2.549732539343734, 4.374664141464968, 2.938163982698783];
  const d = [0.007784695709041462, 0.3224671290700398, 2.445134137142996, 3.754408661907416];
  const lo = 0.02425;
  if (p < lo) {
    const q = Math.sqrt(-2 * Math.log(p));
    return (((((c[0] * q + c[1]) * q + c[2]) * q + c[3]) * q + c[4]) * q + c[5]) /
      ((((d[0] * q + d[1]) * q + d[2]) * q + d[3]) * q + 1);
  }
  if (p > 1 - lo) return -qnorm(1 - p);
  const q = p - 0.5;
  const r = q * q;
  return ((((((a[0] * r + a[1]) * r + a[2]) * r + a[3]) * r + a[4]) * r + a[5]) * q) /
    (((((b[0] * r + b[1]) * r + b[2]) * r + b[3]) * r + b[4]) * r + 1);
}

// An SVG arrow from (x1, y1) to (x2, y2), as a string to place inside an <svg>.
// `pad` keeps both ends clear of the nodes, `bend` bows the line sideways.
export function svgArrow(x1, y1, x2, y2, {
  color = "currentColor", dash = "", width = 1.8, pad = 20, bend = 0, opacity = 1,
} = {}) {
  const len = Math.hypot(x2 - x1, y2 - y1);
  const cx = (x1 + x2) / 2 - (bend * (y2 - y1)) / len;
  const cy = (y1 + y2) / 2 + (bend * (x2 - x1)) / len;
  const unit = (ax, ay, bx, by) => {
    const l = Math.hypot(bx - ax, by - ay);
    return [(bx - ax) / l, (by - ay) / l];
  };
  const [sx, sy] = unit(x1, y1, cx, cy);
  const [ex, ey] = unit(cx, cy, x2, y2);
  const ax = x1 + pad * sx, ay = y1 + pad * sy;
  const bx = x2 - pad * ex, by = y2 - pad * ey;
  const h = 10, w = 4.5;
  const head = `${bx},${by} ${bx - h * ex - w * ey},${by - h * ey + w * ex} ${bx - h * ex + w * ey},${by - h * ey - w * ex}`;
  return `<g opacity="${opacity}">
    <path d="M${ax},${ay} Q${cx},${cy} ${bx - (h - 1) * ex},${by - (h - 1) * ey}" fill="none"
      stroke="${color}" stroke-width="${width}" stroke-dasharray="${dash}"/>
    <polygon points="${head}" fill="${color}"/></g>`;
}
