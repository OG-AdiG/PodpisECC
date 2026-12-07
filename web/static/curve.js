/* Rysowanie krzywej eliptycznej na canvas (obraz edukacyjny). */
window.CurveView = (function () {
  function clear(canvas) {
    const ctx = canvas.getContext("2d");
    ctx.clearRect(0, 0, canvas.width, canvas.height);
  }

  function draw(canvas, data) {
    const ctx = canvas.getContext("2d");
    const W = canvas.width;
    const H = canvas.height;
    ctx.clearRect(0, 0, W, H);

    // tlo
    ctx.fillStyle = "#f7f2e7";
    ctx.fillRect(0, 0, W, H);

    const pad = 48;
    const plotW = W - pad * 2;
    const plotH = H - pad * 2;

    const curve = data.curve || {};
    const p = curve.p || 97;

    // mapa: punkty dyskretne (0..p) + krzywa rzeczywista
    const mapDiscrete = (x, y) => ({
      px: pad + (x / (p - 1)) * plotW,
      py: pad + plotH - (y / (p - 1)) * plotH,
    });

    // osie
    ctx.strokeStyle = "#b7ad98";
    ctx.lineWidth = 1;
    ctx.beginPath();
    ctx.moveTo(pad, pad);
    ctx.lineTo(pad, pad + plotH);
    ctx.lineTo(pad + plotW, pad + plotH);
    ctx.stroke();

    ctx.fillStyle = "#4a5344";
    ctx.font = "12px IBM Plex Mono, monospace";
    ctx.fillText("0", pad - 12, pad + plotH + 14);
    ctx.fillText(String(p - 1), pad + plotW - 18, pad + plotH + 14);
    ctx.fillText(String(p - 1), pad - 28, pad + 8);
    ctx.fillText("x", pad + plotW + 6, pad + plotH + 4);
    ctx.fillText("y", pad - 14, pad - 8);

    // ciagla krzywa nad R — skalujemy do panelu osobno (dla "ladnego obrazka")
    const samples = data.real_samples || [];
    if (samples.length) {
      let xmin = Infinity, xmax = -Infinity, ymax = 0;
      for (const [x, y] of samples) {
        xmin = Math.min(xmin, x);
        xmax = Math.max(xmax, x);
        ymax = Math.max(ymax, Math.abs(y));
      }
      const mapReal = (x, y) => ({
        px: pad + ((x - xmin) / (xmax - xmin || 1)) * plotW,
        py: pad + plotH / 2 - (y / (ymax || 1)) * (plotH * 0.42),
      });

      ctx.strokeStyle = "#0f5c4c";
      ctx.lineWidth = 2;
      // gorna galaz
      ctx.beginPath();
      let started = false;
      const upper = samples.filter((s, i) => i % 2 === 0).sort((a, b) => a[0] - b[0]);
      for (const [x, y] of upper) {
        const m = mapReal(x, y);
        if (!started) {
          ctx.moveTo(m.px, m.py);
          started = true;
        } else {
          ctx.lineTo(m.px, m.py);
        }
      }
      ctx.stroke();
      // dolna galaz
      ctx.beginPath();
      started = false;
      const lower = samples.filter((s, i) => i % 2 === 1).sort((a, b) => a[0] - b[0]);
      for (const [x, y] of lower) {
        const m = mapReal(x, y);
        if (!started) {
          ctx.moveTo(m.px, m.py);
          started = true;
        } else {
          ctx.lineTo(m.px, m.py);
        }
      }
      ctx.stroke();

      // podpis
      ctx.fillStyle = "#0f5c4c";
      ctx.font = "13px DM Sans, sans-serif";
      const eq = (data.curve && data.curve.equation) || "y^2 = x^3 + ax + b";
      ctx.fillText("Krzywa ciagla (nad R): " + eq.replace(" (mod 97)", ""), pad, 22);
    }

    // punkty dyskretne F_p
    const points = data.points || [];
    ctx.fillStyle = "rgba(26,34,24,0.35)";
    for (const pt of points) {
      const m = mapDiscrete(pt.x, pt.y);
      ctx.beginPath();
      ctx.arc(m.px, m.py, 2.2, 0, Math.PI * 2);
      ctx.fill();
    }

    function mark(pt, color, label) {
      if (!pt || pt.infinity) return;
      const m = mapDiscrete(pt.x, pt.y);
      ctx.fillStyle = color;
      ctx.beginPath();
      ctx.arc(m.px, m.py, 6, 0, Math.PI * 2);
      ctx.fill();
      ctx.strokeStyle = "#fff";
      ctx.lineWidth = 1.5;
      ctx.stroke();
      ctx.fillStyle = color;
      ctx.font = "bold 12px DM Sans, sans-serif";
      ctx.fillText(label + " (" + pt.x + "," + pt.y + ")", m.px + 8, m.py - 8);
    }

    const h = data.highlights || {};
    if (h.G || data.G) mark(h.G || data.G, "#1f6b3a", "G");
    if (h.Q || data.public_key) mark(h.Q || data.public_key, "#0f5c4c", "Q");
    if (h.C1) mark(h.C1, "#8b5a00", "C1=kG");
    if (h.shared) mark(h.shared, "#8b1e1e", "S");

    // ramka
    ctx.strokeStyle = "#b7ad98";
    ctx.strokeRect(0.5, 0.5, W - 1, H - 1);
  }

  function toPng(canvas, filename) {
    canvas.toBlob((blob) => {
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = filename || "krzywa_ecc.png";
      a.click();
      URL.revokeObjectURL(url);
    });
  }

  return { draw, clear, toPng };
})();
