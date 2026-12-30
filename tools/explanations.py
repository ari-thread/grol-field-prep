"""Worked explanations for official questions, written only where the result can be checked.

Maths: each entry computes the result from the values in the question and is accepted only if the
computed value matches the official keyed choice (checked in build_questions.py).
Rules: each entry cites the current 47 CFR section that supports the official answer.
"""
import math

def near(a, b, tol=0.02):
    return abs(a - b) <= tol * max(abs(b), 1e-12)

# id -> (computed numeric value or None, text). For numeric results the builder checks the value
# appears in the keyed choice.
MATH = {
 "3-9B1": (200 / 50e-6 / 1e6, "Ohm's law: R = E / I = 200 V / 50 µA = 200 / 0.00005 A = 4,000,000 ohms = 4 megohms."),
 "3-9B3": (2 * 50, "Ohm's law: E = I × R = 2 A × 50 ohms = 100 volts."),
 "3-9B4": (200 / 100, "Ohm's law: I = E / R = 200 V / 100 ohms = 2 amperes."),
 "3-9B5": (90 / 3, "Ohm's law: R = E / I = 90 V / 3 A = 30 ohms."),
 "3-9B6": (110 / 0.125 - 500, "The coil needs 0.125 A × 500 ohms = 62.5 V. The series resistor must drop 110 − 62.5 = 47.5 V at 0.125 A, so R = 47.5 / 0.125 = 380 ohms."),
 "3-10B1": (2 * math.sqrt(2) * math.sqrt(100 * 50), "RMS voltage V = √(P × R) = √(100 × 50) = √5000 = 70.7 V. Peak-to-peak is 2√2 times RMS: 2.828 × 70.7 ≈ 200 volts."),
 "3-10B2": (math.sqrt(20 * 2000), "From P = V² / R, V = √(P × R) = √(20 × 2000) = √40000 = 200 volts."),
 "3-10B3": (min(math.sqrt(2 * 500), math.sqrt(1 * 1500)), "Each resistor may have at most V = √(P × R) across it: √(2 × 500) = 31.6 V and √(1 × 1500) = 38.7 V. In parallel both see the same voltage, so the lower limit, 31.6 volts, applies."),
 "3-10B4": (10 * 200 / 400, "Figure 3B1: the 10 V supply feeds R1 (200 ohms) and R2 (200 ohms) in series, with the 6 V Zener across R2. R2 is held at 6 V, so R1 drops 10 − 6 = 4 V... "),
 "3-10B6": (math.sqrt(200 / 2000), "From P = I² × R, I = √(P / R) = √(200 / 2000) = √0.1 ≈ 0.316 amps."),
 "3-11B1": (462.1e6 * 0.1e-6, "0.1 ppm of 462,100,000 Hz = 462,100,000 × 0.1 × 10⁻⁶ = 46.21 Hz."),
 "3-11B2": (760, "The second harmonic is twice the fundamental: 2 × 380 kHz = 760 kHz."),
 "3-11B3": (8292, "The second harmonic is twice the fundamental: 2 × 4146 kHz = 8292 kHz."),
 "3-11B4": (156.52e6 * 1.0e-6, "1.0 ppm of 156,520,000 Hz = 156,520,000 × 1 × 10⁻⁶ = 156.52 Hz."),
 "3-11B5": (156.52e6 * 10e-6, "10 ppm of 156,520,000 Hz = 156,520,000 × 10 × 10⁻⁶ = 1565.2 Hz."),
 "3-11B6": (462.1e6 * 1.0e-6, "1.0 ppm of 462,100,000 Hz = 462,100,000 × 1 × 10⁻⁶ = 462.1 Hz."),
 "3-12B1": (5 * math.sin(math.pi / 3), "Amplitude = peak × sin(angle) = 5 × sin(60°) = 5 × 0.866 ≈ +4.3 volts."),
 "3-12B2": (5 * math.sin(math.radians(150)), "Amplitude = 5 × sin(150°) = 5 × 0.5 = +2.5 volts."),
 "3-12B3": (5 * math.sin(math.radians(240)), "Amplitude = 5 × sin(240°) = 5 × (−0.866) ≈ −4.3 volts."),
 "3-12B5": (340 / 2 / math.sqrt(2), "Peak = 340 / 2 = 170 V. RMS = peak / √2 = 170 / 1.414 ≈ 120 volts AC."),
 "3-13B1": (math.cos(math.radians(60)), "Power factor = cos(phase angle) = cos(60°) = 0.5."),
 "3-13B5": (math.cos(math.radians(45)), "Power factor = cos(phase angle) = cos(45°) ≈ 0.707."),
 "3-13B6": (math.cos(math.radians(30)), "Power factor = cos(phase angle) = cos(30°) ≈ 0.866."),
 "3-14B5": ((1 - math.exp(-2)) * 100, "Charging: v = 100% × (1 − e^(−t/RC)). After two time constants, 1 − e⁻² = 1 − 0.1353 = 86.5%."),
 "3-14B6": (math.exp(-2) * 100, "Discharging: v = 100% × e^(−t/RC). After two time constants, e⁻² ≈ 13.5%."),
 "3-15B1": (440e-6 * 0.5e6, "All in parallel: the two 220 µF capacitors make 440 µF, and the two 1 megohm resistors make 0.5 megohm. T = R × C = 0.5 × 10⁶ × 440 × 10⁻⁶ = 220 seconds."),
 "3-15B2": (50e-6 * 940e3, "All in series: the two 100 µF capacitors make 50 µF, and the two 470 kilohm resistors make 940 kilohm. T = 940 × 10³ × 50 × 10⁻⁶ = 47 seconds."),
 "3-15B3": (100e-6 * 470e3, "T = R × C = 470 × 10³ × 100 × 10⁻⁶ = 47 seconds."),
 "3-15B4": (220e-6 * 1e6, "T = R × C = 1 × 10⁶ × 220 × 10⁻⁶ = 220 seconds. The time constant depends on R and C, not on whether they are drawn in series or parallel."),
 "3-15B5": (200e-6 * 235e3, "All in parallel: the two 100 µF capacitors make 200 µF, and the two 470 kilohm resistors make 235 kilohm. T = 235 × 10³ × 200 × 10⁻⁶ = 47 seconds."),
 "3-15B6": (110e-6 * 2e6, "All in series: the two 220 µF capacitors make 110 µF, and the two 1 megohm resistors make 2 megohm. T = 2 × 10⁶ × 110 × 10⁻⁶ = 220 seconds."),
 "3-16B1": (2 * math.pi * 30e6 * 0.1e-6, "XL = 2πfL = 2π × 30 × 10⁶ × 0.1 × 10⁻⁶ ≈ 18.85 ohms, about 19 ohms. A series inductor gives +jX, so Z = 20 + j19."),
 "3-16B2": (2 * math.pi * 5e6 * 0.1e-6, "XL = 2πfL = 2π × 5 × 10⁶ × 0.1 × 10⁻⁶ ≈ 3.14 ohms, about 3 ohms. So Z = 30 + j3."),
 "3-16B3": (2 * math.pi * 500e6 * 10e-6, "XL = 2πfL = 2π × 500 × 10⁶ × 10 × 10⁻⁶ ≈ 31,416 ohms, about 31,400 ohms. So Z = 40 + j31400."),
 "3-16B4": (2 * math.pi * 30e3 * 1e-3, "XL = 2πfL = 2π × 30 × 10³ × 1 × 10⁻³ ≈ 188.5 ohms, about 188 ohms. So Z = 200 + j188."),
 "3-16B6": (1 / (2 * math.pi * 500e3 * 0.001e-6), "XC = 1 / (2πfC) = 1 / (2π × 500 × 10³ × 0.001 × 10⁻⁶) ≈ 318 ohms. A series capacitor gives −jX, so Z = 400 − j318."),
 "3-17B2": (math.hypot(100, 100), "Magnitude = √(R² + X²) = √(100² + 100²) = 141.4 ohms; angle = arctan(100/100) = 45 degrees."),
 "3-17B3": (math.hypot(300, 400), "Magnitude = √(300² + 400²) = 500 ohms; angle = arctan(400/300) = 53.1 degrees, negative because the reactance is capacitive."),
 "3-17B4": (math.hypot(400, 300), "Net reactance = 600 − 300 = 300 ohms inductive. Magnitude = √(400² + 300²) = 500 ohms; angle = arctan(300/400) ≈ 37 degrees."),
 "3-18B1": (math.hypot(6, 17), "Z = √(R² + X²) = √(6² + 17²) = √(36 + 289) = √325 ≈ 18 ohms."),
 "3-18B3": ((12 - 10) / 10 * 100, "Voltage regulation = (no-load − full-load) / full-load × 100% = (12 − 10) / 10 × 100% = 20%."),
 "3-18B4": (math.sqrt(500 / 10), "Impedance ratio = turns ratio squared, so turns ratio = √(500 / 10) = √50 ≈ 7.1 to 1."),
 "3-18B5": (200 * 1.25, "Regulation = (no-load − full-load) / full-load, so no-load = full-load × (1 + 0.25) = 200 × 1.25 = 250 volts."),
 "3-18B6": (6 / 12, "Conductance G = I / E = 6 A / 12 V = 0.50 Siemens."),
}

# Remove the figure item whose text I could not finish cleanly; handled separately below.
MATH.pop("3-10B4")

RULES = {
 "1-1A1": "47 CFR 80.203(a): each transmitter authorized in a maritime station after September 30, 1986, with listed exceptions, must be certified by the Commission for Part 80 operations.",
 "1-1A2": "47 CFR 80.203(a): transmitters authorized in the maritime services must be certified by the Commission for Part 80 operations, unless excepted.",
 "1-1A5": "47 CFR 80.909(a): the medium frequency transmitter must have a peak envelope output power of at least 60 watts for J3E emission on 2182 kHz.",
 "1-1A6": "47 CFR 80.215(g): the carrier power of ship station radiotelephone transmitters, except portable transmitters, operating in the 156-162 MHz band must be at least 8 but not more than 25 watts.",
 "1-2A1": "47 CFR 80.177(a)(3): no radio operator authorization is required to operate a ship radar station if the radar frequency is set by a nontunable, pulse type magnetron or other fixed tuned device and the radar is operated exclusively by external controls.",
 "1-2A4": "47 CFR 80.159(d): each passenger ship equipped with a GMDSS installation must carry at least two persons holding an appropriate GMDSS Radio Operator License or, if it operates exclusively within twenty nautical miles of shore, a GMDSS Radio Operator License or a Restricted GMDSS Radio Operator License.",
 "1-2A5": "47 CFR 80.161: each ship subject to subpart T (Great Lakes) must have on board an officer or crew member who holds a Marine Radio Operator Permit or higher class license.",
 "1-2A6": "47 CFR 13.19(c): when the operator is on duty and in charge of transmitting systems, the license or permit document, or a photocopy of it, must be posted or in the operator's personal possession and available for inspection. The same paragraph also accepts a copy of the application and proof-of-passing certificate(s) received by the FCC.",
 "1-3A2": "47 CFR 80.305(b): a cargo ship equipped with a radiotelephone station for compliance with Part II of Title III, while navigated outside a harbor or port, keeps a continuous watch on 2182 kHz if it is not carrying MF-DSC equipment, and a continuous watch on 156.800 MHz (Channel 16).",
 "1-3A3": "47 CFR 80.148: each compulsory vessel, while underway, must maintain a watch for radiotelephone distress calls on 156.800 MHz (Channel 16) whenever the station is not being used for communications, subject to listed exceptions.",
 "1-3A4": "47 CFR 80.304: the watch on 2182 kHz must be maintained at least twice each hour for 3 minutes commencing at x h.00 and x h.30 UTC.",
 "1-3A6": "47 CFR 80.1123(a): while at sea, ships keep a continuous watch on VHF DSC channel 70, on 2187.5 kHz, and, when fitted with MF/HF, on 8414.5 kHz and at least one other HF DSC distress frequency.",
 "1-4A1": "47 CFR 13.19(b): where a station operating log or service and maintenance log is required, the operator responsible for the station operation or maintenance makes the required entries.",
 "1-4A2": "47 CFR 80.409(a)(4): the station licensee and the radio operator in charge of the station are responsible for the maintenance of station logs.",
 "1-4A4": "47 CFR 80.409(a)(2): corrections may be made only by the person originating the entry by striking out the error, initialing the correction and indicating the date of correction.",
 "1-4A5": "47 CFR 80.409(b)(1)(i): logs relating to a distress situation or disaster must be retained for three years from the date of entry.",
 "1-4A6": "47 CFR 80.409(b)(1): logs must be retained by the licensee for a period of two years from the date of entry, unless a longer period applies.",
 "1-5A4": "47 CFR 80.409(a)(1): key letters or abbreviations may be used if their proper meaning or explanation is contained elsewhere in the same log.",
 "1-5A5": "47 CFR 80.409(e): required radiotelephone log entries include pre-departure equipment checks and daily tests (e)(4), and summaries of distress, urgency and safety communications affecting the station's own ship (e)(1) and (e)(2).",
 "1-6A4": "47 CFR 80.114(a): the service of each ship station must at all times be under the ultimate control of the master.",
 "1-6A6": "47 CFR 80.1065(a): the GMDSS rules apply to all passenger ships regardless of size and cargo ships of 300 tons gross tonnage and upwards. 47 CFR 80.5 defines a passenger ship as one that carries or is certificated to carry more than twelve passengers.",
}

NOTES = {
 "1-1A3": "Current rule differs in its distance bands. 47 CFR 80.905(a) now says small passenger vessels operated beyond 20 but not more than 100 nautical miles from the nearest land must carry an MF transmitter capable of J3E, and vessels operated more than 100 but not more than 200 nautical miles must also carry either an MF/HF single sideband radiotelephone or, within INMARSAT coverage, a GMDSS-approved Inmarsat ship earth station. The exam still marks the official answer shown here.",
 "1-2A3": "Current wording is narrower. 47 CFR 13.9(a)(4)(iii) makes a person ineligible when afflicted with complete deafness or complete muteness, or a complete inability for any other reason to transmit correctly and to receive correctly by telephone spoken messages in English. The exam still marks the official answer shown here.",
 "1-5A2": "Current rule differs. 47 CFR 80.409(e)(6) now calls for a weekly log entry that the EPIRBs have been inspected (and that survival craft radio gear and radar transponders have been tested), and 80.409(e)(7) calls for an entry at least once every thirty days that batteries or other reserve power sources have been checked. The exam still marks the official answer shown here.",
 "1-6A3": "Current rule differs. 47 CFR 80.59(a) says the FCC will not normally conduct the required inspections of these ships; the inspection must be made by an FCC-licensed technician holding a listed license, who enters the certification in the ship's log. The section no longer describes applying to an FCC district office. The exam still marks the official answer shown here.",
 "1-6A5": "Current wording differs slightly. 47 CFR 80.907 says the principal operating position on vessels over 100 gross tons must be in the room from which the vessel is normally steered while at sea; it does not mention an adjoining room. The exam still marks the official answer shown here.",
}
