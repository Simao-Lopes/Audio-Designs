# JAN 6418 • R04 | Portable stereo hybrid

**Corrective variant of Tube Headphone project V3. Review only — do not fabricate, connect a battery or listen yet.** The V3 files remain untouched. R04 retains the owner's two valves and the [R03](../Corrective-03-Hybrid/) audio topology. It replaces the manual output switch with automatic supervision and implements a routed board. No daughterboard, USB audio or external boost module.

[KiCad project](JAN6418-R04.kicad_pro) · [PCB](JAN6418-R04.kicad_pcb) · [Schematic PDF](checks/schematic.pdf) · [Circuit and pin register](circuit.csv) · [Assembly map](checks/assembly.png) · [Placement](checks/placement.csv)

|Component side • left edge carries audio controls|Solder side • viewed from below|
|---|---|
|![Front](checks/front.png)|![Rear](checks/rear.png)|

**Decision: B for nominal audio simulation only; whole unit unrated / HOLD.** Nominal 32 Ω criteria: 1 V RMS ±5% at 1 kHz, <1% modeled H2–H10 at that point and both band edges within 0.5 dB. All pass. The switcher, protection response to abrupt power loss, heat, real valve behavior and actual pack require validation. These are engineering screens, not measurements or certification.

## What changed

- **U1/U2:** retained all ten original hole centers at their original absolute KiCad coordinates, with 2.54 mm pitch, 1.8 mm pads and 0.8 mm drills. U1 pin 1 (199.775112, 57.017741) mm, −90°; U2 (199.775112, 80.85) mm, +90°. Copied the V3 footprint and closed its two missing courtyard sides; no pad movement. The old electrical heater connection is **not** copied. Check lead 1 by the dot: plate 1, screen 2, filament − 3, grid 4, filament + 5 per [Raytheon CK6418 pp. 1, 5](https://frank.pocnet.net/sheets/084/c/CK6418.pdf). The owner's confirmation and V3 board are the geometry evidence. [Oatley K272 builds](https://diyaudioprojects.com/Tubes/6418-Tube-Preamp-Headphone-Kit/) support resilient tube damping, not the exact V3 drill pattern. Provide soft, non-load-bearing supports and keep case forces off leads. No reliance on the generic library 3D model for glass clearance.
- **J1/J2:** [SJ1-3513N drawing p. 2](https://www.sameskydevices.com/product/resource/sj1-351xn.pdf), 1 sleeve/GND, 2 tip/L, 3 ring/R. KiCad uses S/T/R. Do not fit switched variants. RV1 is an RK097 dual horizontal candidate; the stock footprint's edge guide and off-board silk moved to User.Drawings, not a cut through the board. Verify log taper, clockwise gain direction and shaft clearance with a real sample.
- **PCB:** 96 × 82 mm outline vs V3 edge bounding box ≈100.07 × 90.38 mm (about 13% smaller by rectangle area). M2.5 holes 4 mm from both edges. Four layers deliberately trade some PCB cost for an unbroken routing reference on [In1](checks/ground.png); [In2](checks/inner.png) also has GND with short MID/RB links. [Front](checks/top.png) and [rear](checks/bottom.png) tracks. 94 routed vias vs 8 legacy, including 52 GND vias, not counting plated footprint holes. LX 6.45 mm total, FB 6.33 mm, both grid nets under 10 mm each and each local op-amp feedback net under 9 mm, all without vias. Lengths are sums of track segments. R04 uses much more SMD than V3. Recheck the longer summing routes and feedback pickup for coupling on a prototype. U7 thermal holes require a suitable via-in-pad process; confirm fill/cap, paste and shop pricing before ordering. Nominal design rules, not a fab quote: clearance 0.15 mm, hole clearance 0.18 mm, min track 0.15 mm, min drill 0.20 mm, edge clearance 0.30 mm, minimum silk clearance 0.10 mm. V3 settings changed only on this candidate; USB locating hole spacing drove the hole clearance. No waivers added. Compact areas use the assembly map instead of crowding silk (C11, C20, R2, R12, R17, R23, R25, R40, R41, R44, R46, R47). Map is reference placement, not pad polarity or a fabrication layer. Placement coordinates from upper-left, +Y down.

## Automatic headphone isolation

**R04 correction · fit R71 = 12 kΩ, not 6.8 kΩ.** No routing or tube geometry change. The original software doubled the trip level: the signal divider halves the signal, but the window extends only half of the R71 drop on each side. The output-referred threshold magnitude is VIN × R71 / (R70 + R71 + R72). At 3.7 V the old hardware would trip at about 122 mV, not 243 mV. Do not mix earlier files with this revision.

[20 Hz false-trip screen](simulation/bass.csv) at 1 V RMS: near the nominal 3.159 V cutoff with 80% effective filter capacitance, independent ±0.1% resistors and 5 mV comparator offset allowance, estimated margin changes from −39.8 to +35.2 mV. This is a steady sine calculation, not a guarantee for subsonic content, actual comparator leakage or changing VIN. A wider window reduces nuisance muting but misses smaller DC faults; at 4.4 V even 250 mV is borderline. This relay does not provide complete protection. Validate both polarities at pack and USB extremes. The sense resistors, filters and signal path are unchanged.

|Event|Circuit response|What still has to be checked|
|---|---|---|
|Unpowered / warm-up|K1 rests on NC 12/22 to R38/R39, 220 Ω precharge; jack on NO 14/24. Commons 11/21 at LAC/RAC. R34/R35 bleed 10 kΩ.|Verify continuity unpowered. No headphones during tests.|
|Healthy supply|U8 watches VIN via 68 kΩ / 10 kΩ (3.159 V nominal). U9 watches RAW via 261 kΩ / 10 kΩ (10.976 V). U8 and U10 can pull PERMIT low. U9 requires both rail and PERMIT continuously good. C62 1.5 µF gives 8.57 s nominal **after** qualification.|Use low-leakage effective capacitance, characterize at temperature. Enable delay is not total time to audio.|
|DC on either output|U10 sinks PERMIT on either polarity. R73–76 and C64/65 average the pre-relay nodes; R70–72 set a window around VIN/2. Q1 releases K1. D3/R67 limit coil flyback. Use matched 0.1% divider and sense resistors.|At 3.7 V, nominal ±209 mV referenced to output, 110 ms filter time constant. USB transitions can mute audio. Not a fast clamp, not latching. It retries after recovery.|
|Switch off / loss of battery|U8 requests mute and R66 pulls down Q1 without drive. SW1 breaks SYS before both regulators. **The supervisor does not disconnect the cell or shut off the converters at low charge.**|Verify low-cell drain, shutdown, sag/recovery cycling and relay release. Do not rely on the pack PCM as a routine power switch.|

[Behavioral model](simulation/protection.py) · [Startup sweep](simulation/startup.csv) · [DC faults](simulation/fault.csv). With an ideal exponential midpoint, ±20% capacitor scaling, 0.6–1.4× timer and 3/6 ms assumed release, make time is 7.44–15.38 s (nominal 11.41 s); modeled startup peak ≤3.79 mV into 32 Ω. A sustained 1 V step at 3.7 V takes about 29–32 ms to disconnect. A sudden forced 6 V-to-zero driver collapse can still dump **up to 5.78 mJ** into 32 Ω before contacts open in this sweep. This is a stress case, not a prediction of actual collapse. Neither pulse energy nor hearing safety is qualified. A welded contact defeats isolation. Test startup, rapid cycling, output capacitor short, supply removal, DC of both polarities, plug insertion, motion and USB transitions with resistors and oscilloscope. If collapse precedes contact opening, add isolated rail hold-up or a faster disconnect; if faults recur, require latched shutdown. No listening release before scope evidence. No deliberate fault injection with a live lithium pack.

[TI TPS3808E DBV Table 5-1, Fig 8-4](https://www.ti.com/lit/ds/symlink/tps3808e.pdf) · [TI TLV1704 PW pin table](https://www.ti.com/lit/ds/symlink/tlv1704.pdf) · [Omron G6K pp. 3, 6](https://omronfs.omron.com/en_US/ecb/products/pdf/en-g6k.pdf) · [AO3400A](https://www.aosmd.com/sites/default/files/res/datasheets/AO3400A.pdf). Coil A1 positive / A2 switched. Approx. 110 mW coil cost while listening. Confirm drain overshoot and contact behavior with the real clamp; datasheet release time alone is insufficient.

## One replaceable pack, not two cells

**1S1P BAK 18650CA-1S-3J** candidate, 3.7 V / 2250 mAh, protected, 10 kΩ NTC. One cell fits the charger, avoids balancing or parallel-cell equalization and meets the modeled load. [BAK specification §§3, 10–11](https://www.farnell.com/datasheets/1806910.pdf): 18.5 × 69 mm ±0.5 mm, 45 ±2 mm leads, red +, yellow NTC, black −, XHP-3. J4 uses [JST XH](https://www.jst.com/wp-content/uploads/2025/06/eXH.pdf) B3B-XH-A, 2.50 mm. **Board pin 1 BAT+, 2 TS, 3 GND.** The pack picture labels wires, not numbered cavities. Check the actual mating view, polarity and temperature curve independently before connecting. No generic interchangeable pinout, reverse-polarity assurance or bare cell holder. Reject mismatched packs.

Mechanical intent: removable single pack across the rear of the unit in its own insulated cradle near J4, separate from the board, converter heat, sharp leads and valve supports. Leave wire slack, strain relief, connector finger access, removal ribbon and a service hatch. No adhesive on the cell, soldering or extra PCB. **Power off, unplug USB and headphones, then unplug by the housing, never the wires. No hot swap.** Check actual lead reach before enclosure work.

Calculated examples: 8.325 Wh nominal × 80% usable, 80% conversion, 23 mA ancillary allowance → about 20.3 h powered idle with relay closed or 8.8 h continuous stereo 1 kHz at the primary test point. Not a music runtime guarantee. U7 charge setpoint ≈445 mA, dedicated 5 V USB supply only, no PD. R24 nominal timer ≈9.07 h. Charge throttling and simultaneous listening can extend charge time or cause a timeout. [BQ24074](https://www.ti.com/lit/ds/symlink/bq24074.pdf) and [TPS61085](https://www.ti.com/lit/ds/symlink/tps61085.pdf): see [R03 power calculations](../Corrective-03-Hybrid/) and [updated screen](simulation/power.csv). About 1.11 W possible charger dissipation in the hot corner before thermal limiting. Confirm inrush, duty, L1 saturation, boost stability, effective ceramic capacitance, diode stress, USB protection, TS limits within pack 0–45 °C charge range, reverse connection, load disconnect and thermal rise. Qualified independent Li-ion and thermal review is required. Use a battery simulator before an actual pack.

## Audio performance • simulated, not measured

![Model results](simulation/response.png)

|Load each|1 kHz RMS each|Proxy THD H2–H10|
|---|---:|---:|
|32 Ω primary|0.9985 V • 31.15 mW|0.887%|
|80 Ω|0.9985 V|0.859%|
|300 Ω|0.9985 V|0.844%|
|16 Ω stress only|0.4998 V|0.461%|

[Transient](simulation/tone.csv) · [Frequency response](simulation/response.csv) · [Feedback](simulation/feedback.csv) · [Bias](simulation/bias.csv) · [Noise and separation](simulation/quality.csv) · [Cable sweep](simulation/cables.csv) · [Return ratio](simulation/loop.csv) · [Current sharing](simulation/sharing.csv)

Same [R03 model assumptions](../Corrective-03-Hybrid/), updated for 100 mΩ closed contacts, detector loading and 1315 Ω coil. Full volume, 100 Ω sources in phase, 1 nF per lead, ideal RAW 12 V, HEAT 1.8 V and VIN 3.7 V. C11/12 nominal 1500 µF, 1200 µF tested. At 32 Ω gain magnitude 3.58; −0.385 dB at 20 Hz and −0.010 dB at 20 kHz relative to 1 kHz. Combined peak RAW current 101.2 mA at 20 Hz. Repeated 1 kHz at 1 and 2 µs steps. Keep R36/37 feedback: 1.902% → 0.887% proxy distortion at approximately equal output. Keep 0.1% gain resistors R40–47. Noise estimate 8.70 µV RMS excludes valve noise, switcher pickup, microphonics and grounding. Not THD+N. Neither the approximate tube law nor adapted TI model establishes real distortion. The detector timing script is separate from SPICE, not an end-to-end startup model.

## Portugal • sourcing snapshot 2026-12-23

|Ref × fitted|MPN / package|Listing|Stock seen|EUR per piece at 1|
|---|---|---|---:|---:|
|J4 pack ×1|18650CA-1S-3J, XHP-3|[Farnell PT 2401852](https://pt.farnell.com/bak-technology/18650ca-1s-3j/rechargeable-batt-li-ion-3-7v/dp/2401852)|1043 previously; recheck blocked (403)|22.10 ex VAT previously|
|U8/9 ×2|TPS3808EG01DBVR SOT-23-6|[DigiKey PT](https://www.digikey.pt/en/products/detail/texas-instruments/TPS3808EG01DBVR/22147117)|12537|1.80|
|U10 ×1|TLV1704AIPWR TSSOP-14|[DigiKey PT](https://www.digikey.pt/en/products/detail/texas-instruments/TLV1704AIPWR/5012683)|20638|3.11|
|K1 ×1|G6K-2P-Y DC12 THT|[DigiKey PT](https://www.digikey.pt/en/products/detail/aratas-formerly-omron-components/G6K-2P-Y-DC12/307653)|20334|4.08 ex VAT|
|J1/2 ×2|SJ1-3513N THT|[DigiKey PT](https://www.digikey.pt/en/products/detail/same-sky-formerly-cui-devices/SJ1-3513N/738686)|3159|1.20|

Unmarked tax basis unconfirmed. Single-piece listings, not delivery guarantees. Check lithium shipping at checkout. No approved fallback per row; do not substitute non-Y relay, other battery polarity or another supervisor without review. Non-E supervisor showed no stock at the two checked listings. See [R03](../Corrective-03-Hybrid/) for retained IC prices. Valves already owned. Remaining fitted BOM including L1, D1, Q1, panel harness, pot, connectors and capacitors not fully purchase- or lifecycle-verified. Check package fits, pulse ratings, leakage and capacitor height. No orders placed.

## Verification and release gates

KiCad 10.0.8, new board and local libraries; schematic in 20211123 syntax. [ERC](checks/erc.json) 0 violations. [DRC](checks/drc.json) 0 violations, 0 opens, 0 parity differences for stored and refilled zones. Review inherited ignored categories in the JSON, including courtyard-related checks. No fabrication rule set supplied. Visual review of layer plots; silk colors illustrative. [Connector and valve library derivatives](JAN.pretty/) based on KiCad footprints and V3; see [KiCad library license](https://www.kicad.org/libraries/license/), CC BY-SA 4.0 with KiCad exception. No manufacturing outputs.

Replay in a copy with Python 3, NumPy, Matplotlib, KiCad CLI, ngspice-46 shared library and the unmodified [TI OPA168x model](https://www.ti.com/lit/zip/SBOM950), hash checked, not redistributed. The adapter handles PSpice table/switch differences and sets 27°C. Local shared library reported missing spinit; the CLI printed a fontconfig warning. Exports were visually inspected. The extracted package reproduced the audio deck and the original eleven CSVs; the R71 correction adds the bass sweep after line-ending normalization.

```sh
kicad-cli sch erc --format json --severity-all -o erc.json JAN6418-R04.kicad_sch
kicad-cli sch export netlist --format kicadxml -o fresh.xml JAN6418-R04.kicad_sch
kicad-cli pcb drc --schematic-parity --refill-zones --severity-all --format json -o drc.json JAN6418-R04.kicad_pcb
python -B simulation/run.py /path/to/ngspice.dll /path/to/OPA168x.LIB
python check.py fresh.xml
python simulation/protection.py
```

127 schematic symbols and 334 unique exported pin identifiers. Electrical parity does not verify each manufacturer's pinout. After qualified review only, check unpowered polarity/shorts, then use a current-limited source and dummy filaments without pack, valves or phones. Confirm TP9 RAW ≈12 V, TP10 AV just below RAW and TP11 MID ≈6 V relative to TP7. Check TP8 relative to TP1/4 separately across 125 Ω dummy loads (≈1.24 V). Stop for excess current, overshoot, cold surge, heat or oscillation. Prove the fault matrix above with dummy loads. Measure actual valve bias, noise, channel balance and load stability before listening. The mechanical release remains blocked pending hardware and safety evidence.
