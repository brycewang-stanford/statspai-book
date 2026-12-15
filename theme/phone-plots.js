// Interactive figures on a phone. Plot draws a figure 640 pixels wide, and a
// phone shrinks it to half of that, text included. This wrapper, which
// tools/vendor.py puts around Plot.plot, draws the figure at the width the
// page has, so the text keeps its size. A figure with wide margins for its
// labels gets a little more room than that and is shrunk a little. So does one
// that asks for it with `phoneWidth`, where labels inside the figure would
// meet. The figure is then measured out of sight and drawn again where text
// runs past its edge or an axis or panel title is too long. On wider screens
// nothing changes.
(plot) => {
  // Width of a text at a font size, roughly: Chinese characters are square.
  const textWidth = (s, fontSize) => [...s].reduce((n, c) => n + (c.charCodeAt(0) > 0x2e7f ? 1 : 0.55), 0) * fontSize;

  // A title over two lines, broken at the space nearest its middle.
  const twoLines = (s) => {
    let at = -1;
    for (let i = s.indexOf(" "); i >= 0; i = s.indexOf(" ", i + 1)) {
      if (at < 0 || Math.abs(i - s.length / 2) < Math.abs(at - s.length / 2)) at = i;
    }
    return at < 0 ? s : `${s.slice(0, at)}\n${s.slice(at + 1)}`;
  };

  function polish(figure, width, fontSize, zoom) {
    for (const e of figure.querySelectorAll("[font-size]")) {
      e.setAttribute("font-size", parseFloat(e.getAttribute("font-size")) * Math.min(1.1, zoom));
    }
    // Show every second, third, ... tick label where all of them do not fit.
    const rows = new Map();
    for (const t of figure.querySelectorAll('g[aria-label="x-axis tick label"] text')) {
      if (!rows.has(t.parentNode)) rows.set(t.parentNode, []);
      rows.get(t.parentNode).push(t);
    }
    for (const row of rows.values()) {
      const at = row.map((t) => ({ t, x: parseFloat((t.getAttribute("transform") || "").slice(10)), w: textWidth(t.textContent, fontSize) }))
        .filter((d) => !isNaN(d.x) && d.w > 0).sort((a, b) => a.x - b.x);
      if (at.some((d) => /[^\d.,%×−+$-]/.test(d.t.textContent))) continue;   // only numbers may go
      const fits = (n) => at.every((d, i) => i % n || !at[i + n] || at[i + n].x - d.x > (d.w + at[i + n].w) / 2 + 3);
      let n = 1;
      while (n < at.length && !fits(n)) n += 1;
      at.forEach((d, i) => { if (i % n) d.t.remove(); });
    }
    return figure;
  }

  // An axis title still longer than the figure is set smaller.
  function fitTitles(figure, width, fontSize) {
    for (const t of figure.querySelectorAll('g[aria-label$="-axis label"] text')) {
      const lines = t.querySelector("tspan") ? [...t.querySelectorAll("tspan")] : [t];
      const fit = (width - 6) / Math.max(...lines.map((l) => textWidth(l.textContent, fontSize)));
      if (fit < 1) t.style.fontSize = `${fontSize * Math.max(0.6, fit)}px`;
    }
    return figure;
  }

  // Measure a figure out of sight. Returns the options to draw it again with,
  // or null where nothing runs past an edge and no title is too long.
  function remeasure(figure, o, panel, fontSize) {
    const svg = figure.matches("svg") ? figure : figure.querySelector(":scope > svg") || figure.querySelector("svg");
    if (!svg) return null;
    const box = document.createElement("div");
    box.style.cssText = `position:absolute;left:-9999px;top:0;width:${o.width}px;visibility:hidden`;
    panel.append(box);
    box.append(figure);
    const frame = svg.getBoundingClientRect();
    const k = frame.width / o.width || 1;
    let left = 0, right = 0;
    for (const t of svg.querySelectorAll("text")) {
      if (!t.textContent.trim()) continue;
      const r = t.getBoundingClientRect();
      left = Math.max(left, (frame.left - r.left) / k);
      right = Math.max(right, (r.right - frame.right) / k);
    }
    const titles = [...svg.querySelectorAll('g[aria-label="fx-axis tick label"] text')]
      .map((t) => t.getBoundingClientRect()).sort((a, b) => a.left - b.left);
    const meet = titles.some((r, i) => titles[i + 1] && r.right + 4 > titles[i + 1].left);
    const long = (axis) => {
      const t = svg.querySelector(`g[aria-label="${axis}-axis label"] text`);
      const label = o[axis]?.label;
      return !!t && typeof label === "string" && label.includes(" ") && t.getBoundingClientRect().width / k > o.width - 6;
    };
    const tallX = long("x"), tallY = long("y");
    let span;
    try { span = (figure.scale("fx") || figure.scale("x"))?.range; } catch { span = undefined; }
    figure.remove();
    box.remove();
    if (left < 1 && right < 1 && !meet && !tallX && !tallY) return null;

    const again = { ...o };
    const line = Math.ceil(fontSize * 1.15);
    const grow = (side, by) => {
      again[side] += by;
      if (again.height !== undefined) again.height += by;
    };
    if (left >= 1) again.marginLeft = (o.marginLeft ?? (span ? Math.min(...span) : 40)) + Math.ceil(left) + 2;
    if (right >= 1) again.marginRight = (o.marginRight ?? (span ? o.width - Math.max(...span) : 20)) + Math.ceil(right) + 2;
    const data = again.width - (again.marginLeft ?? 40) - (again.marginRight ?? 20);
    if (data < 120) again.width += 120 - data;          // the data keep some room; the figure is shrunk a little
    if (tallY) { again.y = { ...o.y, label: twoLines(o.y.label) }; grow("marginTop", line); }
    if (tallX) { again.x = { ...o.x, label: twoLines(o.x.label) }; grow("marginBottom", line); }
    if (meet && o.fx?.tickFormat === undefined) {
      again.fx = { ...o.fx, tickFormat: (d) => twoLines(String(d)) };
      grow("marginTop", line);
    }
    return again;
  }

  return function (options = {}) {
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
    const first = {
      ...options, width, height, marginTop, marginBottom,
      style: typeof style === "string" ? style : { fontSize: `${fontSize}px`, ...style },
    };
    const draw = (o) => polish(plot.call(this, o), o.width, fontSize, zoom);
    const figure = draw(first);
    const again = remeasure(figure, first, panel, fontSize);
    return again ? fitTitles(draw(again), again.width, fontSize) : fitTitles(figure, first.width, fontSize);
  };
}
