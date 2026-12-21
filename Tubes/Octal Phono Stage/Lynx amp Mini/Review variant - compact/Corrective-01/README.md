# Lynx Mini · Corrective revision 01

**Maintenance of the original design, not a new amplifier.** Original authorship is unchanged. This derivative preserves the discrete stages, four-diode bias network, feedback topology, output pair and all-through-hole construction. The legacy files and [first layout candidate](../Changes.md) remain available. No VBE multiplier, extra filter, SMD conversion or new routing.

**Grade B for nominal audio performance only · HOLD for hardware.** The selected circuit meets the nominal full-range gain-flatness, offset and 1 kHz distortion screens in the [rubric](../simulation/README.md). It misses the phase-margin goal and some tolerance corners. It is not rated for continuous operation or 4 Ω use. No bench measurements.

[Open schematic PDF](checks/corrective.pdf) · [Front](checks/front.svg) · [Rear, viewed from front](checks/rear.svg) · [KiCad project](Lynx%20amp%20Mini.kicad_pro)

![Frequency response, bias sensitivity and capacitive load](../simulation/corrective.png)

## What changed from the layout candidate

| Ref | Before → corrective | Reason / remaining check |
|---|---|---|
| C1 | 10 → 150 nF | Correct bass response together with C5. |
| C5 | 10 → 100 nF | Retain C2 at 10 µF and avoid larger 470 nF trial parts. [WIMA MKS 02](https://www.wima.de/en/our-product-range/metallized-capacitors/mks-02/) 63 V families MKS0C031500C00… and MKS0C031000C00… have nominal 4.6 × 3 mm bodies, height 7.5 mm, pitch 2.5 mm. Check suffix, body tolerance and enclosure height. |
| R2 | 56 → 43 kΩ | Lower nominal offset at the cost of input impedance. Recheck with actual pair mismatch and source. |
| R9 | 2.7–3.7 → 3.3 kΩ | Fix the previously ambiguous gain selection at the same value as the baseline simulation. |
| RV2 | 1 kΩ → 100 Ω | Limit the adjustment range without a topology change. At the high end R16 idle current falls from 325 to 82 mA in the 27 °C model. This is **not fail-safe**. Confirm actual trimmer tolerance, pinout and adjustment coverage. |

Schematic note and instance values updated. KiCad 10.0.8 XML comparison confirmed all 30 electrical pin groups unchanged. PCB differences are five value fields only: same 109 numbered TH pads, no routing vias, same outline, connectors, copper and ground plane. ERC 0 errors / 201 warnings; refilled DRC 0 errors / 32 warnings, 0 opens; 23 parity warnings, unchanged. See [raw reports](checks/) and [prior findings](../Changes.md) for library, mounting and harness discrepancies. No rules or exclusions changed. CLI emitted a fontconfig warning; exports rendered. Confirm external J1/J5/J6 wiring and mechanical fit independently.

## ngspice 46 · ±18 V · 8 Ω · 27 °C

| Screen | Result |
|---|---|
| Gain at 1 kHz | 28.00 dB |
| 20 Hz / 38 Hz relative to 1 kHz | −0.21 / −0.17 dB, formerly −11.28 / +5.82 dB |
| Output offset | +2.02 mV, formerly +42.27 mV |
| THD at 1 W, 100 Hz / 1 kHz / 10 kHz | 0.00655 / 0.00630 / 0.00851% |
| 1 kHz, 10 W request | 9.993 W fundamental, 0.01216% THD, 54.3% efficiency, about 8.42 W total circuit loss |
| 1 kHz overload | 13.98 W at 0.0526%; 16.61 W at 4.32%. Sampled points, not a precise clipping threshold. |
| 4 Ω exploratory, 1 kHz | 9.986 W at 0.0246%, about 15.90 W loss; no thermal qualification |
| Rise/fall peak slopes | +11.28 / −12.87 V/µs with 0.9 V input step |
| Model noise, 20 Hz–20 kHz | 38.4 µV RMS; 107.4 dB relative to 10 W, excludes real supply, wiring and environmental noise |
| 19 + 20 kHz, 80 mV peak each | 1 kHz difference product −76.1 dBc relative to 19 kHz; not total IMD |
| Rail ripple attenuation at 100 Hz, positive / negative | 55.1 / 63.7 dB to output, rails injected separately |
| Output impedance at 1 kHz | 5.62 mΩ, idealized damping factor 1423 before wiring, contacts and PCB resistance |

## Why this remains on hold

1. **Stability.** Approximate output feedback voltage injection gives 57° / 18 dB at nominal load against 60° / 10 dB goals. With 100 nF shunting 8 Ω, negative estimated margins and 9.47 dB AC peaking indicate possible oscillation. The AC plot cannot establish stable operation. Raising C3 from 47 to 270 pF improved that estimate but reduced positive slew to 1.88 V/µs and raised 10 kHz distortion near 10 W from 0.021% to 0.327%. Rejected. Evaluate output isolation as a separate experiment, not a silent change to this design.
2. **Bias.** With Q8/Q9 40 °C hotter than ambient and no diode tracking, R16 current rises from 47.6 to 126.6 mA. Forcing D4/D5 to follow the full rise gives 48.5 mA. This is a hypothetical temperature sweep, **not** physical coupling on this PCB. An open RV2 branch still models about 335 mA cold. Verify diode curves, bias tracking and fault limits. Never transfer simulated trim settings to hardware.
3. **Spread and protection.** C1/C5 ±5%, C2 ±20% endpoint combinations reached −1.30 to +0.56 dB in the audio band. Verify selected parts and transistor matching. Symmetric 10 ms rail ramps produced 1.95 V peak at startup and 0.16 V at shutdown. External delayed speaker connection and DC protection remain system requirements, not onboard features.
4. **Before power:** qualified independent review of [output SOA](https://www.onsemi.com/pdf/datasheet/mjl21193-d.pdf), driver losses, heatsink, insulation, fusing and protection is required. Then use current-limited supplies, no speaker, and check offset, R16/R17 drops and temperature; stop for excess current, drift or oscillation. Validate with rated dummy loads, actual harness, scope and thermal soak before considering speakers.

## Follow-up · output isolation and fault experiments (not fitted)

**Decision: preserve the original PCB. The nominal B and hardware hold stand.** [Simulation script](../simulation/isolation.py) · [Results](../simulation/isolation.csv). From the simulation folder run `python isolation.py LIBRARY CARDS` with the same model files as below. These are exploratory circuit changes, not an assembly list.

- **Output:** tested a series inductor (40 mΩ assumed winding) shunted by 4.7 Ω outside both feedback paths. With 8 Ω in parallel with 100 nF, 2 µH moved estimated phase margin from −35.6° to +52.6°, still short of 60°. Do not interpret the unstable baseline AC peak as usable gain. Confirm with real cable, load model, coil saturation and square-wave tests before adopting any network.
- **Trim faults:** modeling loss of the complete RV2 branch with 10 GΩ gave 335 mA through R16. A separate 100 Ω parallel resistor reduced this to 82 mA but also limited normal cold maximum to 14 mA. At a 40 °C output temperature rise the fault still reached 172 mA. Rejected. With the wiper alone open, the strapped end retains the full track; see 100 Ω case. No mechanical tracking or trimmer safety is proven.
- **Supply:** illustrative positive feed 0.1 Ω + 1 µH, capacitor ESR 80 mΩ, ideal negative feed. A lone 100 nF shunt produced a 19.6 dB rail peak near 501 kHz. A 100 µF shunt showed no positive peak in this model; real ESR, ESL, both leads and the supply need characterization before a PCB change.
- **Heat:** at the 10 W test the circuit loss was 8.42 W, not all in the output pair. There is no verified sink-to-air rating, chassis temperature, interface loss or device thermal model. Do not select or drill a heatsink from that number. Keep D4/D5 tracking as a mechanical study until the insulated mounting stack and device curves are known.

## Evidence and rerun

From [simulation](../simulation/) follow the model preparation instructions there, then run `python corrective.py LIBRARY CARDS` and `python stress.py LIBRARY CARDS` with the same shared-library and local card paths as `run.py`. [Operating results](../simulation/corrective.csv) · [stress results](../simulation/stress.csv). Scripts apply the changes to the common deck; R9 was already 3.3 kΩ and RV2 is modeled by its effective resistance, nominally 80 Ω for comparison. Values beyond 100 Ω are historical or fault cases. Tone analysis uses a Hann window over 18 cycles and harmonics 2–10. Loop estimates use −V(out)/V(sense) with series AC injection at both feedback returns, sampled near crossover; no impedance correction or parasitic extraction. DC temperature sweeps are not electrothermal simulations.

**Model correction to earlier notes:** the original schematic text specifies BC546B and BC556B despite generic symbol values. Qucs BC546BP and especially BC556AP are representative, not a verified B-grade pair. The Nexperia 1N4148 card substitutes for 1N4149 in simulation only. Retain the original B grades and diode BOM pending characterization. Do not treat noise, absolute THD, offset or bias predictions as guaranteed specifications.
