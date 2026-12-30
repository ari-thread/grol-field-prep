#!/usr/bin/env python3
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from pages_common import page
ROOT = Path(__file__).resolve().parent.parent

def opts(d, sel):
    return "".join(f'<option value="{k}"{" selected" if k == sel else ""}>{k}</option>' for k in d)

body = """
<p>Formulas are shown with each calculator. Results are rounded for display. These are study aids, not measurement instruments.</p>
<div class="calc">
<div class="card"><h2>Inductive reactance</h2><p><span class="formula">XL = 2πfL</span></p>
<label for="xl-f">Frequency</label><input id="xl-f" type="number" inputmode="decimal" value="7.15"> <select id="xl-fu" aria-label="Frequency unit">""" + opts(["Hz","kHz","MHz","GHz"], "MHz") + """</select>
<label for="xl-l">Inductance</label><input id="xl-l" type="number" inputmode="decimal" value="7"> <select id="xl-lu" aria-label="Inductance unit">""" + opts(["H","mH","µH","nH"], "µH") + """</select>
<p><button class="btn primary" data-calc="xl">Calculate XL</button></p><output id="xl-out" aria-live="polite"></output></div>

<div class="card"><h2>Capacitive reactance</h2><p><span class="formula">XC = 1 / (2πfC)</span></p>
<label for="xc-f">Frequency</label><input id="xc-f" type="number" inputmode="decimal" value="3.6"> <select id="xc-fu" aria-label="Frequency unit">""" + opts(["Hz","kHz","MHz","GHz"], "MHz") + """</select>
<label for="xc-c">Capacitance</label><input id="xc-c" type="number" inputmode="decimal" value="180"> <select id="xc-cu" aria-label="Capacitance unit">""" + opts(["F","µF","nF","pF"], "pF") + """</select>
<p><button class="btn primary" data-calc="xc">Calculate XC</button></p><output id="xc-out" aria-live="polite"></output></div>

<div class="card"><h2>Resonant frequency</h2><p><span class="formula">f = 1 / (2π√(LC))</span></p>
<label for="res-l">Inductance</label><input id="res-l" type="number" inputmode="decimal" value="7"> <select id="res-lu" aria-label="Inductance unit">""" + opts(["H","mH","µH","nH"], "µH") + """</select>
<label for="res-c">Capacitance</label><input id="res-c" type="number" inputmode="decimal" value="180"> <select id="res-cu" aria-label="Capacitance unit">""" + opts(["F","µF","nF","pF"], "pF") + """</select>
<p><button class="btn primary" data-calc="res">Calculate resonance</button></p><output id="res-out" aria-live="polite"></output></div>

<div class="card"><h2>Decibels, power ratio</h2><p><span class="formula">dB = 10 × log10(P2 / P1)</span></p>
<label for="dbp-1">Reference power P1 (any unit)</label><input id="dbp-1" type="number" inputmode="decimal" value="5">
<label for="dbp-2">Power P2 (same unit)</label><input id="dbp-2" type="number" inputmode="decimal" value="10">
<p><button class="btn primary" data-calc="dbp">Calculate dB</button></p><output id="dbp-out" aria-live="polite"></output></div>

<div class="card"><h2>Decibels, voltage ratio</h2><p><span class="formula">dB = 20 × log10(V2 / V1)</span>, with both voltages measured across the same impedance.</p>
<label for="dbv-1">Reference voltage V1</label><input id="dbv-1" type="number" inputmode="decimal" value="1">
<label for="dbv-2">Voltage V2</label><input id="dbv-2" type="number" inputmode="decimal" value="2">
<p><button class="btn primary" data-calc="dbv">Calculate dB</button></p><output id="dbv-out" aria-live="polite"></output></div>

<div class="card"><h2>SWR and reflection coefficient</h2><p><span class="formula">SWR = ZL / Z0</span> or <span class="formula">Z0 / ZL</span> (larger over smaller, resistive loads). <span class="formula">|Γ| = √(Pref / Pfwd)</span>, <span class="formula">SWR = (1 + |Γ|) / (1 − |Γ|)</span>.</p>
<label for="swr-mode">Calculate from</label><select id="swr-mode"><option value="zr">Load and line impedance</option><option value="pf">Forward and reflected power</option></select>
<div id="swr-zr"><label for="swr-z">Line impedance Z0 (ohms)</label><input id="swr-z" type="number" inputmode="decimal" value="50">
<label for="swr-r">Load resistance (ohms)</label><input id="swr-r" type="number" inputmode="decimal" value="100"></div>
<div id="swr-pf" hidden><label for="swr-f">Forward power</label><input id="swr-f" type="number" inputmode="decimal" value="100">
<label for="swr-rv">Reflected power (same unit)</label><input id="swr-rv" type="number" inputmode="decimal" value="11"></div>
<p><button class="btn primary" data-calc="swr">Calculate SWR</button></p><output id="swr-out" aria-live="polite"></output></div>

<div class="card"><h2>Ohm's law and power</h2><p><span class="formula">E = I × R</span> · <span class="formula">P = E × I</span>. Fill in any two of voltage, current and resistance.</p>
<label for="ohm-e">Voltage E (volts)</label><input id="ohm-e" type="number" inputmode="decimal" value="12">
<label for="ohm-i">Current I (amperes)</label><input id="ohm-i" type="number" inputmode="decimal" value="2">
<label for="ohm-r">Resistance R (ohms)</label><input id="ohm-r" type="number" inputmode="decimal" value="">
<p><button class="btn primary" data-calc="ohm">Calculate</button></p><output id="ohm-out" aria-live="polite"></output></div>
</div>

<h2>Worked examples</h2>
<ul>
<li>A 7 µH coil at 7.15 MHz: XL = 2π × 7.15 × 10<sup>6</sup> × 7 × 10<sup>−6</sup> ≈ 314 Ω.</li>
<li>Doubling power is 10 × log10(2) ≈ 3.01 dB. Doubling voltage across the same impedance is 20 × log10(2) ≈ 6.02 dB.</li>
<li>A 100 Ω load on a 50 Ω line: SWR = 100 / 50 = 2:1, and |Γ| = 50 / 150 ≈ 0.333.</li>
<li>12 V across 6 Ω draws 2 A and dissipates 24 W.</li>
</ul>
<noscript><p>The calculators need JavaScript. The formulas above are still readable.</p></noscript>
"""
html = page("grol-electronics-formulas", "GROL Electronics Formulas: Reactance, Resonance, dB, SWR and Ohm's Law Calculator",
 "Free calculator for GROL Element 3 formulas: inductive and capacitive reactance, resonant frequency, decibels, SWR and reflection coefficient, Ohm's law and power.",
 "FREE TOOL", "GROL electronics formula calculator",
 "Work out inductive and capacitive reactance, resonant frequency, decibels, SWR, and Ohm's law with power. Each calculator shows the formula it uses.",
 body, extra_head='<script src="./formulas.js" defer></script>')
(ROOT / "grol-electronics-formulas.html").write_text(html)
print("formulas page written")
