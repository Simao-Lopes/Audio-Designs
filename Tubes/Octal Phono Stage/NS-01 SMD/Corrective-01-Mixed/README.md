# NS-01 · stereo headphone amplifier | R01

**C — corrective review, mixed assembly · HOLD: do not fabricate or power.** The original gain stage and paired output followers, outline, interfaces and existing component positions are retained. The DC paths and right channel are restored in CAD. Both channels meet the proposed small-signal target in a limited model. No hardware measurements or release approval.

[Editable project](NS-01%20SMD.kicad_pro) · [Schematic PDF](checks/schematic.pdf) · [PCB](NS-01%20SMD.kicad_pcb) · [Placement](checks/placement.csv) · [Pin map](checks/pins.json) · [Simulation](simulation/)

![Front above; solder side below, viewed from the rear](checks/silk.png)

### One correction, three original records

At `ade481090700a0e751e6338c817611f6992e5b81`, [#50 Headphone Amp](../../../Headphone%20Amp/Headphone%20Amp.kicad_pcb) and [#67 NS-01 SMD](../NS-01%20SMD.kicad_pcb) have identical PCB files. [#68 NS-01 THT](../../NS-01%20THT/NS-01%20THT.kicad_pcb) differs from #67 in 42 schematic footprint assignments, but the schematic pin networks and the PCB pad/track comparison match. Both NS boards contain 147 SMD pad objects including paste features and 19 through-hole pads. **#68 is not an all-through-hole layout.** R01 derives from #67; it is not a THT conversion. No original replaced.

## What changed and why

| Priority | Legacy finding | R01 correction and check |
|---|---|---|
| Blocking | Series 2.2 µF C21/C22 interrupted both DC feeds. | Route U5.1 directly to VCC and U6.3 to VEE. Connect C21.1/C22.1 to audio GND, leaving pad 2 on its rail. Traced through U1–U3 pins 8/4 and tested the DC topology below. |
| Blocking | U1.7 stopped short of the C24.2/C26.2 branch: schematic endpoints 142.113 and 141.986 mm at y=94.107. The PCB followed the broken netlist, so zero unrouted items did not catch it. | Join those nets in schematic and copper via B.Cu. Attach R_IN to J2.R, C10.2 and C15.2. Check both channels independently in the gain results. |
| Power | +10/−12 V regulation from nominal ±12 V leaves no nominal headroom on the negative side. | Propose L78L05/L79L05 SOT-89, nominal ±5 V. This sacrifices swing and increases dissipation; it is **not** a qualified supply. U5 pads 1/2/3 are OUT/GND/IN in CAD; U6 GND/IN/OUT. U4 pins 1/2 USB return/input, 4 audio common, 5/7 raw −/+, 10 unused. USB_Feed flag documents external drive through L1, not source capability. |
| Assembly | U1 schematic OPA1656 disagreed with board. Extra exposed-pad and paste features under all three SOICs. | Standardize U1–U3 on OPA1678 SOIC-8 (D); delete three pad 9s and twelve associated paste apertures, preserve perimeter pads and identify pin 1. Match J1 designation to Micro-AB footprint, classify its anchors as through-hole and U4 as SMD. Reconcile U4 library ID and J3/D1 footprint assignments to installed artwork. Include local NS symbol/footprint tables; removed model links, no 3D fit claim. |
| Audio | Reconnection alone leaves appreciable bass loss. | C14–C17 and C23–C26: 1 → 4.7 µF in existing 1206 positions. Verify effective capacitance, dielectric distortion and voltage rating before selection. |
| Layout | Original bypass bank is remote from the ICs. | Keep C1–C4/C7–C8; add paired rear 100 nF 0603s C27/28, C29/30, C31/32 at existing supply vias for U1, U2, U3 respectively. Remove short dangling GND stub. Vias 18 → 21: U5 rail, C22 return and right signal. No outline shrink or original placement move. |
| Service | Crowded legend and undersized text. | Replace with connector labels, orientation marks, rear sleeve probes and power hold. Use the placement CSV for small parts and references hidden after assembly. |

Nearest same-rail capacitor pad, projected centre distance in mm (pin 8 / pin 4): U1 4.76 / 9.86 → 2.64 / 2.30; U2 16.27 / 12.40 → 1.69 / 1.72; U3 10.09 / 20.55 → 0.37 / 2.99. This is not routed length or measured loop inductance. Rear tracks interrupt the return pour; validate HF behaviour rather than inferring it from proximity.

[Original copper](checks/before-cu.png) · [Original silk](checks/before-silk.png) · [Original schematic](checks/before-schematic.png) · [R01 schematic](checks/schematic.png)

![R01 copper and mask overlay, front above and mirrored rear below; review graphic only](checks/cu.png)

## Simulation | separate DC and audio tests

**Proposed screen:** both channels 1.90–2.10 V/V at 1 kHz and within ±1 dB relative to 1 kHz from 20 Hz to 20 kHz. Identical 100 Ω sources; test 32 and 300 Ω each with 100 and 1000 pF. AC sweep 1 Hz–100 MHz. Example below: 32 Ω / 100 pF. Only the candidate row is the R01 nominal population.

| Case | L / R at 1 kHz, V/V | Left 20 Hz vs 1 kHz | Decision |
|---|---:|---:|---|
| Original, externally biased | 1.949 / 0 | −5.72 dB | D · broken channel; actual rail path also fails |
| Reconnected, 1 µF | 1.949 / 1.949 | −5.72 dB | Reject bass loss |
| **R01, 4.7 µF** | **1.950 / 1.950** | **−0.33 dB** | Pass linear screen |
| Sensitivity: 3.29 µF effective | 1.950 / 1.950 | −0.67 dB | Pass this scenario, not a tolerance guarantee |

![Small-signal comparison; original and repair left curves coincide](simulation/response.png)

[AC results](simulation/response.csv) · [DC results](simulation/power.csv) · [Stage deck](simulation/stage.cir) · [Rail deck](simulation/rails.cir)

The separate rail test applies ideal ±5 V through the legacy capacitors or corrected 10 mΩ links into 1 kΩ dummy loads: 0/0 V versus +4.99995/−4.99995 V at DC. It tests connectivity, **not** U4–U6 regulation. The AC deck manually represents the signal network with ideal bias, equal simultaneous inputs, single-pole linear amplifiers (100k DC gain, 1 kΩ/994.718 nF pole, 10 Ω output) and original 1 Ω sharing resistors. This is not a TI macromodel. It does not measure crosstalk, clipping, THD+N, noise, stability, supply interaction or bypass effectiveness.

**Replay:** in `simulation`, use 64-bit Python with NumPy and Matplotlib and the ngspice 46 shared library: `python -B run.py "path/to/ngspice.dll"`. The runner varies the decks, writes both CSVs and redraws the plot. A missing spinit warning occurred on the local shared-library run. No vendor binary included.

## KiCad 10.0.8 verification

Legacy formats retained (PCB 20211014, schematic 20211123). Counts below are errors / warnings; parity markers separate. Saved and refilled pours gave the same counts. Links contain full JSON reports.

| Project | ERC | DRC | Parity | Unrouted |
|---|---:|---:|---:|---:|
| [#50](checks/50/) | 4 / 278 | 2 / 86 | 85 | 0 |
| [#67](checks/67/) | 4 / 278 | 2 / 86 | 85 | 0 |
| [#68](checks/68/) | 4 / 279 | 2 / 86 | 125 | 0 |
| [R01](checks/R01/) | 0 / 245 | 0 / 52 | 0 | 0 |

The original ERC errors concerned R_IN and power drive; DRC errors concerned J1/U4 footprint types. Remaining warnings: off-grid endpoints and library footprint mismatches. Reconcile them manually before library updates; avoid bulk substitution. No new exclusions. Inherited project settings ignore missing courtyard and PTH/NPTH inside courtyard checks. The pin comparison checks all 145 mapped pad identifiers against exported schematic nets, with U4.10 separately checked unused. It cannot verify parts against physical samples.

## Assembly and release gates

1. **Unpowered check only:** unplug USB, audio source and headphones. Discharge, confirm zero voltage before selecting Ω. Short the probes to establish lead resistance. Rear **A** = J2.S, **B** = marked J3.S pad. Expect near lead resistance, not an open circuit. These are audio sleeves, **not USB ground**. No bias trim. This does not clear the power hold.
2. Verify exact J1 mating geometry and its footprint edge cut, J3 ACJSMHD985 duplicate/switch contacts with a plug, D1 polarity, regulator tab connections, U4 land pattern, stencil and assembled probe access against drawings and samples. Check shop limits and actual courtyards.
3. Independently qualify a separate current-limited dummy-load supply fixture first. Review USB current allocation, inrush, L1, startup, both rails' minimum/maximum loading, worst-case regulator headroom, thermal limits and ripple. C9 bridges USB return to raw negative; review leakage and grounding. Do not rely on isolation for safety.
4. Only after independent review establishes safe limits: check rail balance and no-signal output DC without headphones, then dummy-load sharing, turn-on transients, oscillation, clipping, THD+N and temperature. Stop on current limiting, missing rail, abnormal DC, heating or oscillation. No live targets approved. **C** means a passing limited signal model with unresolved supply and parts validation, not a listening score. Hardware performance remains unrated.

### Manufacturer references

[TI OPA1678, SBOS855E fig. 5-3](https://www.ti.com/lit/ds/symlink/opa1678.pdf) · [CUI PESE1-M, 2023-11-30, dual output table and pinout](https://www.mouser.com/datasheet/2/670/pese1_m-1596013.pdf) · [ST L78L](https://www.st.com/resource/en/datasheet/l78l.pdf) · [ST L79L, rev 19 fig. 2 and table 3](https://www.st.com/resource/en/datasheet/l79l.pdf). Confirm exact orderable packages before committing to a BOM.
