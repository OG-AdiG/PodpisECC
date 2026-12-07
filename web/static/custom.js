(function () {
  const CUSTOM_HISTORY_KEY = "podpis_ecc_custom_history";

  const state = {
    curveId: "toy97",
    curveData: null,
    alice: null,
    bob: null,
    lastEncrypt: null,
    lastDrawPayload: null,
    animTimer: null,
  };

  function $(id) {
    return document.getElementById(id);
  }

  function notify(message, type, title) {
    if (typeof window.notify === "function") {
      window.notify(message, type, title);
      return;
    }
    alert(message);
  }

  function show(el, html, kind) {
    if (!el) return;
    el.classList.remove("hidden", "ok", "bad", "warn");
    if (kind) el.classList.add(kind);
    el.innerHTML = html;
  }

  function escapeHtml(s) {
    return String(s)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  async function readJson(res) {
    const text = await res.text();
    try {
      return JSON.parse(text);
    } catch {
      throw new Error(text || "Bledna odpowiedz serwera");
    }
  }

  function setLegend(text) {
    const el = $("curve-legend");
    if (el) el.textContent = text;
  }

  function drawCurve(data) {
    const canvas = $("curve-canvas");
    if (!canvas || !window.CurveView) return;
    state.lastDrawPayload = data;
    window.CurveView.draw(canvas, data);
  }

  function addCustomHistory(text) {
    let items = [];
    try {
      items = JSON.parse(sessionStorage.getItem(CUSTOM_HISTORY_KEY) || "[]");
    } catch {
      items = [];
    }
    items.unshift({ t: new Date().toLocaleTimeString("pl-PL"), text });
    sessionStorage.setItem(CUSTOM_HISTORY_KEY, JSON.stringify(items.slice(0, 50)));
    renderCustomHistory();
  }

  function renderCustomHistory() {
    const list = $("custom-history");
    if (!list) return;
    let items = [];
    try {
      items = JSON.parse(sessionStorage.getItem(CUSTOM_HISTORY_KEY) || "[]");
    } catch {
      items = [];
    }
    if (!items.length) {
      list.innerHTML = '<li class="empty">Brak operacji wlasnego ECC w tej sesji.</li>';
      return;
    }
    list.innerHTML = items
      .map((i) => `<li>[${i.t}] ${escapeHtml(i.text)}</li>`)
      .join("");
  }

  function currentCurveId() {
    return ($("custom-curve-id")?.value || "toy97");
  }

  function renderParams(c) {
    const box = $("curve-params");
    if (!box || !c) return;
    box.innerHTML = `<table>
      <tr><th>Nazwa</th><td>${escapeHtml(c.name || c.id)}</td></tr>
      <tr><th>Równanie</th><td><code>${escapeHtml(c.equation)}</code></td></tr>
      <tr><th>p, a, b</th><td>${c.p}, ${c.a}, ${c.b}</td></tr>
      <tr><th>Generator G</th><td>(${c.G.x}, ${c.G.y})</td></tr>
      <tr><th>Rząd n</th><td>${c.n}</td></tr>
      <tr><th>Liczba punktów |E|</th><td>${c.point_count || c.points?.length || "?"}</td></tr>
    </table>`;
  }

  function keysSummary() {
    const a = state.alice
      ? `Alicja: d=${state.alice.private_key}, Q=(${state.alice.public_key.x},${state.alice.public_key.y})`
      : "Alicja: brak";
    const b = state.bob
      ? `Bob: d=${state.bob.private_key}, Q=(${state.bob.public_key.x},${state.bob.public_key.y})`
      : "Bob: brak";
    return `<p><strong>${a}</strong></p><p><strong>${b}</strong></p>`;
  }

  // ----- Tabs -----
  document.querySelectorAll(".tab").forEach((btn) => {
    btn.addEventListener("click", () => {
      document.querySelectorAll(".tab").forEach((b) => {
        b.classList.remove("active");
        b.setAttribute("aria-selected", "false");
      });
      document.querySelectorAll(".tab-panel").forEach((p) => p.classList.remove("active"));
      btn.classList.add("active");
      btn.setAttribute("aria-selected", "true");
      const panel = $("panel-" + btn.dataset.tab);
      if (panel) panel.classList.add("active");
      if (btn.dataset.tab === "custom") loadCurve();
    });
  });

  async function loadCurve() {
    try {
      state.curveId = currentCurveId();
      const res = await fetch("/api/custom/curve?id=" + encodeURIComponent(state.curveId));
      const data = await readJson(res);
      if (!res.ok) throw new Error(data.error || "Nie udalo sie pobrac krzywej");
      state.curveData = data;
      renderParams(data);
      drawCurve({
        curve: data,
        points: data.points,
        real_samples: data.real_samples,
        G: data.G,
        highlights: { G: data.G },
      });
      setLegend(
        `${data.equation} · |E|=${data.point_count} · G=(${data.G.x},${data.G.y}) · n=${data.n}`
      );
    } catch (err) {
      notify(err.message, "bad", "Krzywa");
    }
  }

  $("custom-curve-id")?.addEventListener("change", () => {
    state.alice = null;
    state.bob = null;
    state.lastEncrypt = null;
    show($("custom-keys-result"), "<p>Zmieniono krzywa — wygeneruj ponownie klucze Alicji i Boba.</p>", "warn");
    loadCurve();
    addCustomHistory("Zmiana krzywej na " + currentCurveId());
  });

  $("btn-save-curve")?.addEventListener("click", () => {
    const canvas = $("curve-canvas");
    if (!canvas) return;
    window.CurveView.toPng(canvas, "krzywa_ecc.png");
    notify("Zapisano obrazek PNG", "ok", "Obrazek");
  });

  async function generatePerson(who) {
    const box = $("custom-keys-result");
    try {
      const fd = new FormData();
      fd.append("curve_id", currentCurveId());
      const res = await fetch("/api/custom/generate-keys", { method: "POST", body: fd });
      const data = await readJson(res);
      if (!res.ok) throw new Error(data.error || "Blad generowania");
      const person = {
        private_key: data.private_key,
        public_key: data.public_key,
        curve: data.curve,
      };
      if (who === "alice") state.alice = person;
      else state.bob = person;

      drawCurve({
        curve: data.curve,
        points: data.points,
        real_samples: data.real_samples,
        G: data.G,
        highlights: {
          G: data.G,
          Q: who === "bob" ? data.public_key : state.bob?.public_key,
        },
      });
      setLegend(`Wygenerowano klucze ${who === "alice" ? "Alicji" : "Boba"} — Q zaznaczone na krzywej`);
      show(box, keysSummary() + `<p class="meta">${escapeHtml(data.curve.equation)}</p>`, "ok");
      notify(`Wygenerowano klucze ${who === "alice" ? "Alicji" : "Boba"}`, "ok", "Klucze");
      addCustomHistory(
        `Klucze ${who}: d=${person.private_key}, Q=(${person.public_key.x},${person.public_key.y})`
      );
    } catch (err) {
      show(box, `<p><strong>Blad:</strong> ${escapeHtml(err.message)}</p>`, "bad");
      notify(err.message, "bad", "Klucze");
      addCustomHistory("Blad kluczy: " + err.message);
    }
  }

  $("btn-keys-alice")?.addEventListener("click", () => generatePerson("alice"));
  $("btn-keys-bob")?.addEventListener("click", () => generatePerson("bob"));

  async function animateSteps(payload) {
    if (!payload?.steps) return;
    if (state.animTimer) clearInterval(state.animTimer);
    const status = $("anim-status");
    let i = 0;
    const run = () => {
      if (i >= payload.steps.length) {
        clearInterval(state.animTimer);
        state.animTimer = null;
        drawCurve({
          curve: payload.curve,
          points: payload.points,
          real_samples: payload.real_samples,
          G: payload.G,
          highlights: payload.highlights,
        });
        if (status) status.textContent = "Animacja zakonczona — wszystkie punkty naraz.";
        return;
      }
      const step = payload.steps[i];
      const highlights = {};
      highlights[step.id === "S" ? "shared" : step.id] = step.point;
      if (step.id !== "G") highlights.G = payload.G;
      drawCurve({
        curve: payload.curve,
        points: payload.points,
        real_samples: payload.real_samples,
        G: payload.G,
        highlights,
      });
      if (status) status.textContent = `Krok ${i + 1}/${payload.steps.length}: ${step.label}`;
      i += 1;
    };
    run();
    state.animTimer = setInterval(run, 900);
  }

  $("btn-anim-steps")?.addEventListener("click", () => {
    if (!state.lastEncrypt?.steps) {
      notify("Najpierw zaszyfruj — wtedy sa kroki G → C1 → S", "warn", "Animacja");
      return;
    }
    animateSteps(state.lastEncrypt);
    addCustomHistory("Animacja krokow G → C1 → S");
  });

  $("btn-custom-encrypt")?.addEventListener("click", async () => {
    const box = $("custom-encrypt-result");
    try {
      if (!state.bob?.public_key) throw new Error("Najpierw wygeneruj klucze Boba (odbiorca)");
      if (!state.alice) notify("Alicja nie ma jeszcze kluczy — to OK, szyfrujemy do Boba", "info");
      const message = ($("custom-message").value || "").trim();
      if (!message) throw new Error("Wpisz wiadomosc");

      const fd = new FormData();
      fd.append("message", message);
      fd.append("pub_x", String(state.bob.public_key.x));
      fd.append("pub_y", String(state.bob.public_key.y));
      fd.append("curve_id", currentCurveId());
      const res = await fetch("/api/custom/encrypt", { method: "POST", body: fd });
      const data = await readJson(res);
      if (!res.ok) throw new Error(data.error || "Blad szyfrowania");
      state.lastEncrypt = data;
      await animateSteps(data);
      setLegend(`Szyfrowanie do Boba · k=${data.k} · wspólny punkt + XOR`);
      show(
        box,
        `<p>${escapeHtml(data.scheme || "Wspólny punkt + XOR")}</p>
         <p>Alicja szyfruje do <strong>Boba</strong> (jego Q).</p>
         <p>k=${data.k}, C1=(${data.C1.x},${data.C1.y}), S=(${data.shared_point.x},${data.shared_point.y})</p>
         <p>Szyfrogram:</p><pre>${escapeHtml(data.ciphertext)}</pre>`,
        "ok"
      );
      notify("Zaszyfrowano do Boba — odtworzono kroki na krzywej", "ok", "Szyfrowanie");
      addCustomHistory(
        `Encrypt k=${data.k} C1=(${data.C1.x},${data.C1.y}) S=(${data.shared_point.x},${data.shared_point.y}) OK`
      );
    } catch (err) {
      show(box, `<p><strong>Blad:</strong> ${escapeHtml(err.message)}</p>`, "bad");
      notify(err.message, "bad", "Szyfrowanie");
      addCustomHistory("Encrypt FAIL: " + err.message);
    }
  });

  function fmtPoint(p) {
    if (!p || p.infinity) return "∞";
    return `(${p.x}, ${p.y})`;
  }

  function shortHex(h, n = 28) {
    const s = String(h || "");
    return s.length <= n ? s : s.slice(0, n) + "…";
  }

  function decryptToast(kind, ok, ctx) {
    const {
      d,
      usedC1,
      expectedC1,
      usedCt,
      expectedCt,
      plaintext,
      error,
      aliceD,
      bobD,
    } = ctx;

    if (kind === "bob") {
      if (ok) {
        return {
          title: "Odszyfrowanie — Bob",
          type: "ok",
          message:
            `d Boba = ${d}\n` +
            `C1 = ${fmtPoint(usedC1)}\n` +
            `tekst = "${plaintext}"`,
        };
      }
      return {
        title: "Odszyfrowanie — Bob",
        type: "bad",
        message:
          `d Boba = ${d}\n` +
          `C1 = ${fmtPoint(usedC1)}\n` +
          `szyfrogram = ${shortHex(usedCt)}\n` +
          (error || "Nie udało się odszyfrować"),
      };
    }

    if (kind === "alice") {
      return {
        title: "Odszyfrowanie — Alicja",
        type: ok ? "ok" : "bad",
        message:
          `d podano (Alicja) = ${aliceD ?? d}\n` +
          `d oczekiwano (Bob) = ${bobD ?? "?"}\n` +
          `C1 = ${fmtPoint(usedC1)}\n` +
          `szyfrogram = ${shortHex(usedCt)}` +
          (ok ? `\ntekst = "${plaintext}"` : `\n${error || "zły klucz — FAIL"}`),
      };
    }

    if (kind === "bad-c1") {
      return {
        title: "Zepsuty C1",
        type: ok ? "ok" : "bad",
        message:
          `C1 podano = ${fmtPoint(usedC1)}\n` +
          `C1 oczekiwano = ${fmtPoint(expectedC1)}\n` +
          `d Boba = ${d}\n` +
          (ok ? `tekst = "${plaintext}"` : error || "C1 nie pasuje — FAIL"),
      };
    }

    if (kind === "bad-ct") {
      return {
        title: "Zepsuty szyfrogram",
        type: ok ? "ok" : "bad",
        message:
          `szyfrogram podano = ${shortHex(usedCt)}\n` +
          `szyfrogram oczekiwano = ${shortHex(expectedCt)}\n` +
          `C1 = ${fmtPoint(usedC1)}\n` +
          `d Boba = ${d}\n` +
          (ok ? `tekst = "${plaintext}"` : error || "szyfrogram nie pasuje — FAIL"),
      };
    }

    return {
      title: "Odszyfrowanie",
      type: ok ? "ok" : "bad",
      message: ok ? `tekst = "${plaintext}"` : error || "FAIL",
    };
  }

  async function decryptWith(d, label, opts = {}) {
    const box = $("custom-decrypt-result");
    const kind = opts.kind || "generic";
    try {
      if (!state.lastEncrypt) throw new Error("Najpierw zaszyfruj wiadomosc");
      const expectedC1 = state.lastEncrypt.C1;
      const expectedCt = state.lastEncrypt.ciphertext;
      const C1 = opts.c1 || expectedC1;
      const ct = opts.ciphertext != null ? opts.ciphertext : expectedCt;
      const fd = new FormData();
      fd.append("c1_x", String(C1.x));
      fd.append("c1_y", String(C1.y));
      fd.append("ciphertext", ct);
      fd.append("private_key", String(d));
      fd.append("curve_id", currentCurveId());
      const res = await fetch("/api/custom/decrypt", { method: "POST", body: fd });
      const data = await readJson(res);
      const ctx = {
        d,
        usedC1: C1,
        expectedC1,
        usedCt: ct,
        expectedCt,
        plaintext: data.plaintext,
        error: data.error || data.message,
        aliceD: state.alice?.private_key,
        bobD: state.bob?.private_key,
      };
      const toast = decryptToast(kind, !(!res.ok || data.ok === false), ctx);

      if (!res.ok || data.ok === false) {
        const msg = data.error || data.message || "Nie udalo sie odszyfrowac";
        let details = "";
        if (kind === "alice") {
          details = `<p>d Alicji = <code>${escapeHtml(String(ctx.aliceD ?? d))}</code>, d Boba = <code>${escapeHtml(String(ctx.bobD ?? "?"))}</code></p>`;
        } else if (kind === "bad-c1") {
          details =
            `<p>C1 podano: <code>${escapeHtml(fmtPoint(C1))}</code></p>` +
            `<p>C1 oczekiwano: <code>${escapeHtml(fmtPoint(expectedC1))}</code></p>`;
        } else if (kind === "bad-ct") {
          details =
            `<p>Szyfrogram podano: <code>${escapeHtml(shortHex(ct, 40))}</code></p>` +
            `<p>Szyfrogram oczekiwano: <code>${escapeHtml(shortHex(expectedCt, 40))}</code></p>`;
        }
        show(
          box,
          `<p><strong>FAIL (${escapeHtml(label)}):</strong> ${escapeHtml(msg)}</p>${details}`,
          "bad"
        );
        notify(toast.message, toast.type, toast.title);
        addCustomHistory(`Decrypt ${label} FAIL: ${msg}`);
        if (data.shared_point && !data.shared_point.infinity) {
          drawCurve({
            curve: data.curve || state.lastEncrypt.curve,
            points: data.points || state.lastEncrypt.points,
            real_samples: data.real_samples || state.lastEncrypt.real_samples,
            G: data.G || state.lastEncrypt.G,
            highlights: { shared: data.shared_point, C1, G: data.G || state.lastEncrypt.G },
          });
        }
        return;
      }
      drawCurve({
        curve: data.curve,
        points: data.points,
        real_samples: data.real_samples,
        G: data.G,
        highlights: { shared: data.shared_point, C1, G: data.G },
      });
      setLegend(`Odszyfrowanie ${label}: S=(${data.shared_point.x},${data.shared_point.y})`);
      show(
        box,
        `<p><strong>OK (${escapeHtml(label)})</strong></p>
         <p>d = <code>${escapeHtml(String(d))}</code>, C1 = <code>${escapeHtml(fmtPoint(C1))}</code></p>
         <p>Punkt S=(${data.shared_point.x}, ${data.shared_point.y})</p>
         <p>Tekst: <code>${escapeHtml(data.plaintext)}</code></p>`,
        "ok"
      );
      notify(toast.message, toast.type, toast.title);
      addCustomHistory(
        `Decrypt ${label} OK S=(${data.shared_point.x},${data.shared_point.y}) text="${data.plaintext}"`
      );
    } catch (err) {
      show(box, `<p><strong>Blad:</strong> ${escapeHtml(err.message)}</p>`, "bad");
      notify(err.message, "bad", "Odszyfrowanie");
      addCustomHistory(`Decrypt ${label} FAIL: ${err.message}`);
    }
  }

  $("btn-decrypt-bob")?.addEventListener("click", () => {
    if (!state.bob) {
      notify("Brak kluczy Boba", "bad");
      return;
    }
    decryptWith(state.bob.private_key, "Bob", { kind: "bob" });
  });

  $("btn-decrypt-alice")?.addEventListener("click", () => {
    if (!state.alice) {
      notify("Najpierw wygeneruj klucze Alicji (do testu negatywnego)", "warn");
      return;
    }
    decryptWith(state.alice.private_key, "Alicja", { kind: "alice" });
  });

  $("btn-decrypt-bad-c1")?.addEventListener("click", () => {
    if (!state.bob || !state.lastEncrypt) {
      notify("Najpierw klucze Boba i szyfrowanie", "warn");
      return;
    }
    const bad = {
      ...state.lastEncrypt.C1,
      x: (state.lastEncrypt.C1.x + 1) % (state.lastEncrypt.curve?.p || 97),
    };
    decryptWith(state.bob.private_key, "zepsuty C1", { kind: "bad-c1", c1: bad });
  });

  $("btn-decrypt-bad-ct")?.addEventListener("click", () => {
    if (!state.bob || !state.lastEncrypt) {
      notify("Najpierw klucze Boba i szyfrowanie", "warn");
      return;
    }
    let bad = state.lastEncrypt.ciphertext || "";
    bad = bad.length >= 2 ? "ff" + bad.slice(2) : "deadbeef";
    decryptWith(state.bob.private_key, "zepsuty szyfrogram", {
      kind: "bad-ct",
      ciphertext: bad,
    });
  });

  $("btn-export-json")?.addEventListener("click", () => {
    const payload = {
      curve_id: currentCurveId(),
      alice: state.alice,
      bob: state.bob,
      lastEncrypt: state.lastEncrypt
        ? {
            k: state.lastEncrypt.k,
            C1: state.lastEncrypt.C1,
            shared_point: state.lastEncrypt.shared_point,
            ciphertext: state.lastEncrypt.ciphertext,
            scheme: state.lastEncrypt.scheme,
            curve: state.lastEncrypt.curve,
          }
        : null,
    };
    const text = JSON.stringify(payload, null, 2);
    $("custom-session-json").value = text;
    downloadText(text, "ecc_session.json");
    notify("Wyeksportowano sesje JSON", "ok", "Eksport");
    addCustomHistory("Eksport sesji JSON");
  });

  $("btn-import-json")?.addEventListener("click", () => {
    try {
      const raw = ($("custom-session-json").value || "").trim();
      if (!raw) throw new Error("Wklej JSON sesji do pola");
      const data = JSON.parse(raw);
      if (data.curve_id) {
        $("custom-curve-id").value = data.curve_id;
        state.curveId = data.curve_id;
      }
      state.alice = data.alice || null;
      state.bob = data.bob || null;
      state.lastEncrypt = data.lastEncrypt || null;
      show($("custom-keys-result"), keysSummary(), "ok");
      if (state.lastEncrypt) {
        show(
          $("custom-encrypt-result"),
          `<p>Zaimprtowano szyfrogram.</p><pre>${escapeHtml(state.lastEncrypt.ciphertext || "")}</pre>`,
          "ok"
        );
      }
      loadCurve();
      notify("Zaimprtowano sesje", "ok", "Import");
      addCustomHistory("Import sesji JSON");
    } catch (err) {
      notify(err.message, "bad", "Import");
      addCustomHistory("Import FAIL: " + err.message);
    }
  });

  function downloadText(text, filename) {
    const url = URL.createObjectURL(new Blob([text], { type: "application/json" }));
    const a = document.createElement("a");
    a.href = url;
    a.download = filename;
    a.click();
    URL.revokeObjectURL(url);
  }

  $("btn-clear-custom-history")?.addEventListener("click", () => {
    sessionStorage.removeItem(CUSTOM_HISTORY_KEY);
    renderCustomHistory();
    notify("Wyczyszczono historie wlasnego ECC", "info");
  });

  renderCustomHistory();
})();
