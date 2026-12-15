// Interactive figures on a phone. Plot draws a figure 640 pixels wide, and a
// phone shrinks it to half of that, text included. This wrapper, which
// tools/vendor.py puts around Plot.plot, draws the figure at the width the
// page has, so the text keeps its size. A figure with wide margins for its
// labels gets a little more room than that and is shrunk a little. So does one
// that asks for it with `phoneWidth`, where labels inside the figure would
// meet. On wider screens nothing changes.
(plot) => function (options = {}) {
  const panel = document.querySelector(".interactive") || document.querySelector("main");
  if (!panel) return plot.call(this, options);
  const css = getComputedStyle(panel);
  const room = panel.clientWidth - parseFloat(css.paddingLeft) - parseFloat(css.paddingRight);
  const asked = options.width ?? 640;
  if (!(room > 0 && room < 500 && room < asked)) return plot.call(this, options);

  const { marginLeft = 40, marginRight = 20, style } = options;
  let { marginTop, marginBottom, height } = options;
  const width = Math.min(asked, Math.max(room, marginLeft + marginRight + 160, options.phoneWidth ?? 0));
  const zoom = Math.min(1.25, width / room);
  const fontSize = 11 * zoom;
  // A figure with a width of its own has proportions to keep.
  if (height !== undefined && options.width !== undefined) height = Math.max(250, height * width / asked);
  // Larger text needs more room between the axes and their labels.
  if (marginTop === undefined) {
    marginTop = options.fx ? 42 : 26;                  // panel titles stand under the axis title
    if (height !== undefined) height += marginTop - 20;
  }
  if (marginBottom === undefined) { marginBottom = 36; if (height !== undefined) height += 6; }
  const figure = plot.call(this, {
    ...options, width, height, marginTop, marginBottom,
    style: typeof style === "string" ? style : { fontSize: `${fontSize}px`, ...style },
  });

  for (const e of figure.querySelectorAll("[font-size]")) {
    e.setAttribute("font-size", parseFloat(e.getAttribute("font-size")) * Math.min(1.1, zoom));
  }
  const size = (s) => [...s].reduce((n, c) => n + (c.charCodeAt(0) > 0x2e7f ? 1 : 0.55), 0) * fontSize;
  // An axis title longer than the figure is set smaller.
  for (const t of figure.querySelectorAll('g[aria-label$="-axis label"] text')) {
    const fit = (width - 6) / size(t.textContent);
    if (fit < 1) t.style.fontSize = `${fontSize * Math.max(0.6, fit)}px`;
  }
  // Show every second, third, ... tick label where all of them do not fit.
  const rows = new Map();
  for (const t of figure.querySelectorAll('g[aria-label="x-axis tick label"] text')) {
    if (!rows.has(t.parentNode)) rows.set(t.parentNode, []);
    rows.get(t.parentNode).push(t);
  }
  for (const row of rows.values()) {
    const at = row.map((t) => ({ t, x: parseFloat((t.getAttribute("transform") || "").slice(10)), w: size(t.textContent) }))
      .filter((d) => !isNaN(d.x) && d.w > 0).sort((a, b) => a.x - b.x);
    if (at.some((d) => /[^\d.,%×−+$-]/.test(d.t.textContent))) continue;   // only numbers may go
    const fits = (n) => at.every((d, i) => i % n || !at[i + n] || at[i + n].x - d.x > (d.w + at[i + n].w) / 2 + 3);
    let n = 1;
    while (n < at.length && !fits(n)) n += 1;
    at.forEach((d, i) => { if (i % n) d.t.remove(); });
  }
  return figure;
}
