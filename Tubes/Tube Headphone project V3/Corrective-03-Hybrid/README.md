# JAN 6418 · Portable stereo / R03

**Corrective variant of Tube Headphone project V3 · engineering review only · NOT FOR BUILD**

[Editable schematic](JAN6418-R03.kicad_sch) · [Zoomable PDF](checks/schematic.pdf) · [Pin and value register](circuit.csv) · [ERC](checks/erc.json) · [Netlist](checks/net.xml) · [Simulation](simulation/)

The two owner-supplied valves remain the voltage stage. Each drives a pair of solid-state amplifiers sharing the headphone current. The proposed single board charges one protected 18650 from USB-C; it does not need a USB DAC or external boost board. USB carries power only. No battery, tubes or headphones were connected. Keep the [legacy design](../Review-01-Baseline/) unpowered. [R02](../Review-02-18650/) was a separate driver experiment, not this BOM. The original files and authorship are unchanged.

## Decision • retain the feedback variant for validation

**Nominal audio screen: pass. Complete amplifier: unrated / hold.** The 32 Ω model meets the engineering screen of 1 V RMS within 5% at 1 kHz on both channels, both band edges within 0.5 dB of midband, and proxy harmonic distortion below 1% at that test point. This does not establish a hardware quality tier. The dominant uncertainties are the two real valves, switcher coupling, battery safety and loss of power with headphones attached. No PCB, DRC, parity check, enclosure release or bench results are claimed.

![Bass response and stereo test waveform](simulation/response.png)

### Stereo load tests — not maximum power ratings

|Per side | Target at 1 kHz | Simulated RMS | Power per side | Proxy H2–H10 |
|---|---:|---:|---:|---:|
|32 Ω primary |1 V|0.9985 V|31.15 mW|0.885%|
|80 Ω |1 V|0.9985 V|12.46 mW|0.858%|
|300 Ω |1 V|0.9985 V|3.32 mW|0.844%|
|16 Ω stress only |0.5 V|0.4998 V|15.61 mW|0.458%|

[Transient records](simulation/tone.csv) use the same in-phase stimulus on both channels, 100 Ω source resistance each, RV1 fully up, PLAY, 1 nF cable per side, 1200 µF effective output capacitors and separately scaled input for each load. At 32 Ω the source is 0.3941 V peak; halving maximum timestep from 2 to 1 µs leaves the 1 kHz estimate at 0.885%. At 20 Hz the same drive produces 0.956 V RMS, with combined RAW demand peaking at 92.1 mA versus 43.5 mA at 1 kHz. Eight cycles, last two resampled; not a long settling or startup test. Headphone sensitivity and real impedance are unknown. This is not a loudness recommendation.

### What changed and why

|Risk / reference | Correction | Evidence and limits |
|---|---|---|
|Legacy U4 connection and missing boost rectification | Replace the old supply with U7 → SW1 → U4/U6. D1 anode LX, cathode RAW. SW1 breaks SYS, since EN alone would leave the boost diode path. | [Pin audit](check.py); switching and faults not simulated. |
|Heater overvoltage and orientation | U6 supplies 1.8 V to pin 5, pin 3 returns through its own 56 Ω R32/R33. Pins 1+2 tied to plate; pin 4 grid. | For 125 Ω warm, divider alone gives 1.243 V and 9.94 mA. [Bias sweep](simulation/bias.csv) gives 1.130–1.336 V across modeled warm filaments. 25 Ω cold assumption gives 22.2 mA initially; verify cold surge before fitting valves. |
|Plate isolation and bias | R4/R14 and C5/C15 filter each plate feed; R2/R3 68 kΩ loads. C8/C7 must be nonpolar. R7/R8 + C9 set driver midpoint, not headphone return. | Nominal simulated plate 10.05 V, F− 0.558 V, MID approximately 5.98 V relative to GND. No bias trim. |
|Excess gain and distortion | R30/R31 10 kΩ, R36/R37 68 kΩ feedback from LAC/RAC before mute to the respective grid. C34/C35 22 pF C0G provide a defined plate capacitance. | [Controlled comparison](simulation/feedback.csv): 1 kΩ input without global feedback vs selected network, otherwise same R03 circuit. Gain magnitude 8.93 → 3.59; 1.896% → 0.885% at 0.998 V approximately. Both channels invert. Not a measurement of V3. |
|Output current and sharing | U3/U5 OPA1688IDR, independent DC feedback, AC gain 3 per half, R15–18 2.2 Ω each. Use 0.1% R40–47. | [Opposing ratios plus 2 mV skew](simulation/sharing.csv): estimated circulating component 9.41 mA peak at 1% vs 1.35 mA at 0.1%. Verify real imbalance and package heat. |
|Cable peaking | C50–53 100 pF C0G across local 2 kΩ arms, not a shunt across headphones. | [Isolated drivers](simulation/cables.csv), global path opened: essentially zero compensation peaks at 4.09 dB; 90–110 pF stays below 0.001 dB in sweep. [Outer loop](simulation/loop.csv): approximate series injection at left feedback resistor, 2 nF cable, 5–40 pF additional plate capacitance, varied emission. Sampled crossings at least 100° from −180°. Not a multiloop margin guarantee. Check at intermediate volume, complex loads and actual layout. |
|Bass loss | C11/C12 1500 µF, positive toward SUM. | [32 Ω at 20 Hz](simulation/response.csv): 220 µF trial −1.397 dB; selected −0.367 dB, −0.385 dB at −20% capacitance. At 20 kHz −0.010 dB. 16 Ω at 1200 µF narrowly misses the bass screen. |
|Jack wiring, pops | J1/J2 functional T/R/S, sleeve GND. SW2/SW3 are two poles of **one** break-before-make DPDT; MUTE isolates the jack and uses R38/R39 220 Ω. R34/R35 bleed 10 kΩ. | Nominal precharge RC 0.323 s, MID RC 1.1 s. Neither is a safe delay. Manual mute is not fail-safe. Loss of battery or discharge of output capacitors into phones is a release blocker. |

[Noise calculation in SPICE](simulation/quality.csv): 8.73 µV RMS, 20 Hz–20 kHz, equivalent 101.18 dB relative to 1 V at 32 Ω. Modeled separation at 20 Hz 83.9 dB. **Not system SNR or THD+N**: no tube noise, converter ripple, heater pickup, microphonics, connector impedance or PCB coupling. Do not infer the real noise floor from these figures.

## Power path — calculations, not a converter simulation

- J3 USB-C sink: separate 5.1 kΩ CC resistors. Dedicated compatible 5 V adapter only; no enumeration, PD negotiation or compliance claim. Common ground with analogue input. Check ESD, inrush and USB ground-loop hum. U7 remains powered for charging with SW1 off.
- [BQ24074](https://www.ti.com/lit/ds/symlink/bq24074.pdf) rev N, pp. 7–13, Fig 7-2 and Table 7-2. EN2 low, EN1 high: USB500 mode, 450–500 mA input limit. R22 2 kΩ 1% sets about 445 mA (395–492 mA bounds), R24 68 kΩ gives nominal 9.07 h. Charge current falls with system demand; battery may supplement. Estimate about 1.11 W charging alone at 5.25 V in, 3 V cell and upper charge setting before throttling. Verify exposed pad 17 to GND, thermal copper, termination, timer, temperature and DPPM with chosen pack.
- J4 requires a **keyed protected 1S 4.2 V Li-ion 18650 pack** with cell-contact 10 kΩ NTC and compatible curve. No loose cell, no NTC bypass. Pins 1 BAT, 2 TS, 3 GND are design intent, not a seller pinout. Independently qualify protection, reverse connection, short circuit, undervoltage shutdown before pack cutoff, cold/hot behavior, allowable charge rate and load disconnect. Require qualified independent Li-ion and thermal review before battery use.
- [TPS61085](https://www.ti.com/lit/ds/symlink/tps61085.pdf) rev B pp. 3–4, 9 Fig 8: 3.3 µH, PMEG2010AEH, two 10 µF 25 V outputs, R26/C28 47 kΩ/1.6 nF, C27 100 nF. R12/R13 158 kΩ/18.2 kΩ 1% predicts 11.985 V (11.697–12.281 static). [Screen](simulation/power.csv) assumes 75%, 0.9 MHz, L at −20%, 3–4.4 V in and up to 150 mA at 12.35 V: estimated peak 1.34 A vs 2 A minimum switch limit. Not proof of startup or duty margin. Validate saturation at fault current, effective ceramic capacitance, diode stress, loop compensation and 220 µF inrush behind R11 4.7 Ω. Do not equate steady-state screen with simultaneous full charging.
- [TLV755P](https://www.ti.com/lit/ds/symlink/tlv755p.pdf) rev D DBV pin table; [OPA1688](https://www.ti.com/lit/ds/symlink/opa1688.pdf) rev A D package pin functions. [Raytheon CK6418](https://frank.pocnet.net/sheets/084/c/CK6418.pdf) 30 Sep 1955 pp. 1, 5: 1.25 V / 10 mA filament, dot by lead 1. Confirm actual JAN markings, polarity, lead order and dimensions. Do not assume the reference sheet identifies this pair.

## Portugal • preliminary sourcing / 2026-12-23

|Ref × fitted|MPN / package|Portugal listing|Stock seen|Single-unit tier, EUR each|
|---|---|---|---:|---:|
|U7 ×1|BQ24074RGTR / VQFN-16 + EP|[DigiKey](https://www.digikey.pt/en/products/detail/texas-instruments/BQ24074RGTR/2047269)|6329|2.23 tax unknown|
|U4 ×1|TPS61085PWR / TSSOP-8|[DigiKey](https://www.digikey.pt/en/products/detail/texas-instruments/TPS61085PWR/1880908)|3330|2.66 tax unknown|
|U6 ×1|TLV75518PDBVR / SOT-23-5|[TME](https://www.tme.eu/pt/en/details/tlv75518pdbvr/ldo-fixed-voltage-regulators/texas-instruments/)|1127|0.37 net / 0.45 gross|
|U3, U5 ×2|OPA1688IDR / SOIC-8|[TME](https://www.tme.eu/pt/en/details/opa1688idr/rtv-audio-integrated-circuits/texas-instruments/)|2157|2.25 net / 2.77 gross|

DigiKey €4.89 tax unknown; TME €4.87 net. **Not a delivered BOM**. Single-unit listings; reconfirm order multiples, lifecycle and stock. Single verified seller per row, no approved second source. Do not substitute DGKR for PWR. Check whether consolidating shipping is cheaper. U1/U2 already owned. Remaining parts including protection, cell assembly, magnetics, capacitors, hardware and controls not procurement-cleared. Footprints in circuit.csv are placeholders or blank; not an assembly list.

## Verification and replay

[Sheet preview](checks/schematic.png) · KiCad 10.0.8, new 20211123-format schematic with local symbols, legacy project settings retained. **0 errors, 0 warnings, 0 exclusions**; see JSON for inherited ignored checks (single global label, four-way junction, SPICE model, footprint filter). 102 symbols and 259 XML pins; includes test points and separate switch poles. Flags on VIN and AV describe the feeds through SW1 and R11. No new waivers. Visual review of schematic export only. Same-name labels are connected. Netlist paths made relative for publication.

Run from this directory in a working copy with Python 3, NumPy, Matplotlib, KiCad CLI, ngspice-46 shared library and the unmodified [TI SBOM950 model](https://www.ti.com/lit/zip/SBOM950) OPA168x.LIB (hash checked in script). No vendor binary or library is redistributed.

```sh
kicad-cli sch erc --severity-all --format json --exit-code-violations -o fresh.json JAN6418-R03.kicad_sch
kicad-cli sch export netlist --format kicadxml -o fresh.xml JAN6418-R03.kicad_sch
python -B simulation/run.py /path/to/ngspice.dll /path/to/OPA168x.LIB
python check.py fresh.xml
```

[run.py](simulation/run.py) regenerates [the deck](simulation/audio.cir), injecting the adapted model in memory for desktop.inc. Explicit 27 °C model parameter, PSpice table conversion and midpoint switch approximation; local library warned about missing spinit. The approximate triode law in Bt uses the Raytheon curve as a guide, referenced to F−; no grid current or distributed filament model. Emission factors 0.65–1.35 are sensitivity trials, not production limits. Estimated grid and plate strays 10 and 15 pF. RAW and HEAT are ideal sources, not a model of U4/U6/U7. The XML check compares the component register, pin assignments and the PLAY/full-volume reduction with the audio deck. Replayed on extraction: matching deck and all nine CSV datasets after line-ending normalization.

## Before layout and listening

1. Confirm actual tube markings, lead spacing, resilient support and pack drawing. Verify jack insertion contacts, RV1 gang order and linked mute pole numbering by continuity. Select actual passives and confirm polarity, working voltage, ripple, leakage and package sizes. Resolve automatic fail-safe disconnect for startup, shutdown, brownout and output faults before listening.
2. Reserve a quiet input/valve end away from L1/LX, charging heat and switch loops. Keep C31/C32 at supply pins, feedback components against their respective pins, R30/R31 at grids, paired output paths symmetrical. Keep a continuous return, confine charger/boost pulses and headphone sleeve current away from grid reference. Keep the pack away from heat and protected against puncture. No dimension freeze until mechanical stack, land patterns and thermal review clear.
3. Proposed rear legend: **POWER OFF • CELL OUT • CHECK POLARITY / MUTE FIRST • NO PHONES / TP7 GND • DC V ONLY**. TP8 HEAT, TP9 RAW, TP10 AV, TP11 MID. TP1/4 are F−, TP2/5 plate, TP3/6 pre-switch AC. Do not print proxy bias targets. Validate actual accessible probe pairs on the mirrored rear artwork.
4. After independent design review only: test on a current-limited laboratory supply with pack, tubes and headphones absent, MUTE selected, dummy filaments and resistive loads. Verify no shorts first. Check TP8 relative to TP1/4 across each dummy, then TP9–11 relative to TP7. Stop for unexpected current limit, wrong polarity, rail overshoot, oscillation or rising temperature. Capture cold surge before risking valves. Validate charger with a battery simulator and temperature fault cases before a protected pack. Scope both sides of mute through startup, plug insertion, USB transitions, forced supply collapse and recovery. Reject unsafe pulses or sustained DC. Measure real distortion, gain, noise, channel balance and thermal rise into dummy loads. No headphone or enclosure release until all gates pass.
