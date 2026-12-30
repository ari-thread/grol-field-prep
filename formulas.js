/* GROL Field Prep formula calculator. All formulas use SI units internally. */
(function () {
  "use strict";
  const PI2 = 2 * Math.PI;
  const FREQ = { Hz: 1, kHz: 1e3, MHz: 1e6, GHz: 1e9 };
  const IND = { H: 1, mH: 1e-3, "µH": 1e-6, nH: 1e-9 };
  const CAP = { F: 1, "µF": 1e-6, nF: 1e-9, pF: 1e-12 };

  function num(id) {
    const el = document.getElementById(id);
    const v = parseFloat(el.value);
    return Number.isFinite(v) ? v : NaN;
  }
  function unit(id) { return document.getElementById(id).value; }
  function fmt(x, digits) {
    if (!Number.isFinite(x)) return "—";
    const a = Math.abs(x);
    if (a !== 0 && (a >= 1e6 || a < 1e-3)) return x.toExponential(4);
    return Number(x.toPrecision(digits || 5)).toString();
  }
  function eng(x, base) {
    const steps = [[1e9, "G"], [1e6, "M"], [1e3, "k"], [1, ""], [1e-3, "m"], [1e-6, "µ"], [1e-9, "n"], [1e-12, "p"]];
    const a = Math.abs(x);
    for (const [m, p] of steps) if (a >= m) return fmt(x / m) + " " + p + base;
    return fmt(x) + " " + base;
  }
  function out(id, text) { document.getElementById(id).textContent = text; }
  function bad(id) { out(id, "Enter positive numbers in every box."); }

  const calc = {
    xl() {
      const f = num("xl-f") * FREQ[unit("xl-fu")], l = num("xl-l") * IND[unit("xl-lu")];
      if (!(f > 0 && l > 0)) return bad("xl-out");
      out("xl-out", "XL = 2πfL = " + eng(PI2 * f * l, "Ω"));
    },
    xc() {
      const f = num("xc-f") * FREQ[unit("xc-fu")], c = num("xc-c") * CAP[unit("xc-cu")];
      if (!(f > 0 && c > 0)) return bad("xc-out");
      out("xc-out", "XC = 1 / (2πfC) = " + eng(1 / (PI2 * f * c), "Ω"));
    },
    res() {
      const l = num("res-l") * IND[unit("res-lu")], c = num("res-c") * CAP[unit("res-cu")];
      if (!(l > 0 && c > 0)) return bad("res-out");
      out("res-out", "f = 1 / (2π√(LC)) = " + eng(1 / (PI2 * Math.sqrt(l * c)), "Hz"));
    },
    dbp() {
      const p1 = num("dbp-1"), p2 = num("dbp-2");
      if (!(p1 > 0 && p2 > 0)) return bad("dbp-out");
      out("dbp-out", "dB = 10 × log10(P2 / P1) = " + fmt(10 * Math.log10(p2 / p1)) + " dB");
    },
    dbv() {
      const v1 = num("dbv-1"), v2 = num("dbv-2");
      if (!(v1 > 0 && v2 > 0)) return bad("dbv-out");
      out("dbv-out", "dB = 20 × log10(V2 / V1) = " + fmt(20 * Math.log10(v2 / v1)) + " dB (same impedance)");
    },
    swr() {
      const mode = unit("swr-mode");
      if (mode === "zr") {
        const z = num("swr-z"), r = num("swr-r");
        if (!(z > 0 && r > 0)) return bad("swr-out");
        const s = Math.max(z, r) / Math.min(z, r);
        const g = Math.abs(z - r) / (z + r);
        out("swr-out", "SWR = " + fmt(s) + ":1 · reflection coefficient |Γ| = " + fmt(g) + " · return loss " + (g > 0 ? fmt(-20 * Math.log10(g)) + " dB" : "infinite (perfect match)"));
      } else {
        const f = num("swr-f"), r = num("swr-rv");
        if (!(f > 0 && r >= 0 && r < f)) { out("swr-out", "Enter forward power above zero and reflected power from zero up to, but not including, the forward power."); return; }
        const g = Math.sqrt(r / f);
        out("swr-out", "|Γ| = √(Pref / Pfwd) = " + fmt(g) + " · SWR = (1 + |Γ|) / (1 − |Γ|) = " + fmt((1 + g) / (1 - g)) + ":1");
      }
    },
    ohm() {
      const e = num("ohm-e"), i = num("ohm-i"), r = num("ohm-r");
      const have = [e, i, r].filter(Number.isFinite).length;
      if (have !== 2) { out("ohm-out", "Fill in exactly two of voltage, current and resistance."); return; }
      let E = e, I = i, R = r;
      if (!Number.isFinite(E)) E = I * R;
      if (!Number.isFinite(I)) { if (R === 0) { out("ohm-out", "Resistance must not be zero."); return; } I = E / R; }
      if (!Number.isFinite(R)) { if (I === 0) { out("ohm-out", "Current must not be zero."); return; } R = E / I; }
      out("ohm-out", "E = " + fmt(E) + " V · I = " + fmt(I) + " A · R = " + fmt(R) + " Ω · P = E × I = " + fmt(E * I) + " W");
    }
  };

  document.querySelectorAll("[data-calc]").forEach(b => b.addEventListener("click", () => calc[b.dataset.calc]()));
  document.querySelectorAll(".calc input").forEach(inp => inp.addEventListener("keydown", e => {
    if (e.key === "Enter") { e.preventDefault(); const b = inp.closest(".card").querySelector("[data-calc]"); if (b) calc[b.dataset.calc](); }
  }));
  const modeSel = document.getElementById("swr-mode");
  if (modeSel) modeSel.addEventListener("change", () => {
    const zr = modeSel.value === "zr";
    document.getElementById("swr-zr").hidden = !zr;
    document.getElementById("swr-pf").hidden = zr;
  });
  window.GROL_CALC = calc;
})();
