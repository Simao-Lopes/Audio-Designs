# LynxZ desktop THT · 65 / Corrective 01

**Stereo discrete amplifier · D — DC power screen failed · Audio quality unrated**

> **Do not fabricate or power the original or this candidate.** This is a layout correction to the [legacy project](../), not a new amplifier. It retains the original circuit, including the unresolved supply connection. Review the routing changes independently of any future electrical redesign.

[Editable schematic](LynxZ%20desktop%20THT.kicad_sch) · [Board](LynxZ%20desktop%20THT.kicad_pcb) · [Checks](checks/) · [Simulation](simulation/)

## Why the power screen failed

```text
+24 V ── R24.1 [82 Ω] R24.2 ──┬── R25.2 [82 Ω] R25.1 ── −24 V
                              └── X: Q3.1, Q4.1, Q5.3, Q6.3, C15.1 and others
```

Both resistor ends meet on `Net-(Q3-C)` in the schematic and net 15 `Net-(C11-Pad2)` on the board. X is **not** necessarily ground. Moving X to reduce one resistor's loss increases the other's. The two vertical DIN0207 footprints carry no documented power rating in this project. There is no evidence for safe dissipation at the required power.

**Calculation.** For stiff ±24 V and nominal 82 Ω, total loss is `[(24−X)² + (24+X)²]/82` W. Its minimum is 14.049 W at X = 0 V; at least one resistor must dissipate ≥7.024 W. This bound holds even outside the simulated interval. It does not predict where X settles or how the supplies limit current.

**Final simulation · ngspice 46, 27 °C.** An ideal test voltage forces X across the rails in 0.1 V steps. This isolates what no bias adjustment can fix. Both revisions have identical exported schematic pin groups and values; the same reduced deck applies to both. The runner checks all 481 points against the formula.

![Dissipation against forced node voltage](simulation/power.png)

| X | R24 | R25 | Combined |
|---:|---:|---:|---:|
| −24 V | 28.098 W | 0 W | 28.098 W |
| 0 V | 7.024 W | 7.024 W | 14.049 W |
| +24 V | 0 W | 28.098 W | 28.098 W |

[Raw sweep](simulation/sweep.csv) · [SPICE deck](simulation/fault.cir) · [Runner](simulation/run.py) · [KiCad net extracts](checks/topology.json). From `simulation/`, use 64-bit Python with NumPy and Matplotlib: `python run.py "C:/path/to/ngspice.dll"` (KiCad 10.0.8 bundle). The local engine warned of missing `spinit`; the deck uses only built-in sources and resistors. CSV currents are positive from rail to X. No transistor models, audio drive, speaker load, thermal model or bench measurements. **D** means the documented build fails the prerequisite for proceeding: supportable DC dissipation. It is not a sound-quality score or proof that no signal would pass.

**Related designs:** exported V3, V4 Full, SPLIT and LynxZ Desktop AMP schematics share the same branch. SPLIT and LynxZ Desktop AMP explicitly specify **3 W** each, below even the best balanced case. Hold these versions for review as well. This comparison does not verify their PCB routing. V3 is not a corrective reference.

## What changed in this copy

| Problem | Correction | Verification |
|---|---|---|
| R3.2 near C9.1 route | Move horizontal run from Y 106.56 to 106.36 mm and adjust both diagonals | Clearance marker gone |
| Two R10.2 conflicts near Q2.3 | Move bend and merge the tiny intermediate segment | Both markers gone |
| Q4.2 diagonal near via at (153.95, 128.84) mm | Offset diagonal, retain via | Marker gone |
| Dangling front copper | Remove nine reported stubs; [exact old/new segments](checks/tracks.json) include locked objects and the merged segment | 457 → 447 segments; zero dangling markers or opens |
| Three open spade courtyards | Align top edge with both sides at ±4.21 mm; make STEP paths project-relative under `models/` | Six malformed markers gone; STEP not bundled, fit unverified |
| Ambiguous revision | Add schematic hold notice; retain legacy PCB 20211014 and schematic 20211123, project settings and attribution | KiCad export succeeds; no electrical changes |

No thinner traces, new parts or new layer changes. All 178 numbered PCB pads are through-hole. Placement, pad geometry, net assignments, outline, cutouts and 20 vias retained. The rear copper is interrupted by the central cutouts; shrinking the board or removing returns before resolving the transistor and heatsink envelopes would be premature. The front legend remains crowded.

![KiCad front, back viewed through board, and schematic](view.png)

## KiCad 10.0.8 checks

| Check | Original | Corrective 01 |
|---|---:|---:|
| [DRC before](checks/before.drc.json) / [after](checks/after.drc.json), refill, errors / warnings | 36 / 278 | 26 / 269 |
| [Stored before](checks/before.stored.json) / [after](checks/after.stored.json), errors / warnings | 36 / 278 | 26 / 269 |
| Opens / schematic parity markers, refill | 0 / 212 | 0 / 212 |
| [ERC before](checks/before.erc.json) / [after](checks/after.erc.json), errors / warnings | 6 / 355 | 6 / 355 |

All remaining DRC errors are courtyard overlaps (including R9/C14, D7/Q10, C15/C20). All ERC errors are undriven power pins. No new exclusions; inherited missing-courtyard and PTH/NPTH-inside-courtyard ignores remain. See JSON for all markers, including legend and legacy library warnings. Zero opens does not mean schematic parity.

## Conditions for another revision

1. Recover the intended front-end supply/reference circuit and expected DC node voltages. Do not simply split X or fit hotter resistors: X also biases both channels. Check a separate corrected supply model with dummy loads, rail tolerance, current limits, startup and dissipation before integration.
2. Reconcile R22/R23 (`1508`, fixed 1206 schematic) with `Bias 1/2` (3296W footprints, pins 1/2 connected, 3 floating). Establish actual range and safe wiper-failure behavior before modeling idle current.
3. Confirm Q11/Q14 TIP35 and Q12/Q13 TIP42 suffixes, ratings, lead order, tab isolation and cooling. The uniform horizontal TO-247 placement cannot be assumed: compare [ST TIP35C, p. 1](https://www.st.com/resource/en/datasheet/tip35c.pdf) and [onsemi TIP42 family, p. 1](https://www.onsemi.com/pdf/datasheet/tip41a-d.pdf). These are package references, not approved substitutions. Resolve all physical conflicts with actual part outlines.
4. Separate the schematic AC supply (J1/J2, F1/F2, PS1/PS2, L1–L4) from the PCB's three DC spades. **Never connect AC to these spades.** Require independent qualified mains and power-stage review. Reconcile board references and rerun ERC, parity and DRC without suppressing failures.
5. Only then assess full-amplifier DC offset, bias and thermal drift, loop stability with reactive loads, response, THD versus delivered power, clipping and noise. No power-up procedure is authorized for this revision.
