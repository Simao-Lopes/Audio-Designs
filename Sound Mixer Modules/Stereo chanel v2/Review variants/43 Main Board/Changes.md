# #43 — V2 mixer Main Board · review candidate

**Status: awaiting your review. Not a fabrication package.** Open `candidate/Main Board.kicad_pro` in KiCad 10. The original checkout and its byte-identical PCB copy under the Perfboard project were not edited. The candidate PCB was saved in the KiCad 10 board format; the project settings file was restored byte-for-byte, and the edited schematic keeps its legacy file-format version.

## What changed and why

| Problem | Correction | Verification |
|---|---|---|
| `J22.2` and `J24.2` include repeated physical pads. Several were netless even though both RCA returns are on `J16.2` in the schematic and the existing B.Cu tracks actually terminate there. This produced four shorting and five mask-bridge markers. | Assigned the schematic return to **all three physical pad-2 instances on each jack**. J22.1 and J24.1 keep their distinct signal nets. Did not tie this input return to chassis or general `GND`, and did not add a wiring bridge. | Compared the schematic-exported pad map with the candidate PCB; the four shorting and five mask-bridge markers disappeared. Verify sleeve and bracket contacts on the **actual** jack with a continuity meter. |
| The positive rail was split in the schematic: the wire at `58.928, 160.909 mm` missed the junction at `58.801, 160.909 mm`. J7/J9 positive power sat on a separate schematic net even though the PCB grouped them with J1/J3/J5. | Joined the wire at the existing junction, removed the duplicate junction and labelled the rails `MIX_VPLUS`/`MIX_VMINUS`. Added power flags to the existing external positive/negative rails and return, plus a note about the external split supply. | Exported netlist confirms J1/J3/J5/J7/J9 pin 1 are on a single positive rail, pin 2 is GND and pin 3 is the negative rail. Positive/negative are distinct. All three original ERC errors cleared. |
| PCB positive-rail run stopped short of J1.1. R13.1 and R14.1 (both GND) were each disconnected from the intended ground return. | Terminated both sides of the positive rail at the J1.1 through-hole centre and removed the redundant rear stub. Added 0.40 mm connections from R13/R14 grounds to J13.2 via two new ground vias. | All three original unconnected-item markers gone. Local pad coordinates and original-vs-candidate track totals are in the checks. |
| J2–J9 ground contacts each showed incomplete B.Cu thermal connections after refilling the original. | Made **only pad 2 at J2–J9** a direct copper-to-zone connection and refilled. This is a physical copper change, not a DRC waiver. Other pad thermal defaults were not touched. | All eight markers gone. The direct plane connections can need more heat to solder; inspect wetting on the actual copper stackup and verify that the assembly process can accommodate them. |
| No explicit high-frequency rail bypass at U1. | Added C3/C4, nonpolar 100 nF ceramic, 0805, on B.Cu close to U1.8/U1.4, with short rail connections and local ground returns. Placement is on the opposite face from the op amp socket. | KiCad schematic and PCB agree on both capacitor nets. [TI NE5532 Rev. K](https://www.ti.com/lit/ds/symlink/ne5532.pdf) pin table and Layout recommend a 0.1 µF ceramic from each rail to ground. Exact MPN and rated voltage remain BOM decisions tied to the supply (50 V X7R is a candidate specification, not a chosen part). |
| Legacy net names obscured parity. | Reconciled by schematic pad membership, not by string replacement of similarly named nets. Kept all existing active footprints in place, the original Edge.Cuts, and connector/mechanical interfaces. | Compared both editable PCBs with pcbnew. Added 12 track segments and 2 vias; removed 1 stub and adjusted the 2 positive-rail track ends. No movement of existing footprints. |

## Checks (errors / warnings)

| Check | Original | Candidate |
|---|---:|---:|
| DRC, including missing connections | 20 / 138 | 0 / 135 |
| Unconnected items (included above) | 3 | 0 |
| Schematic ERC | 3 / 323 | 0 / 331 |
| PCB–schematic parity warnings | 146 | 40 |

Both DRC reports use refilled zones: the original refill was in memory; the candidate uses the saved refill. No rules or exclusions were added or relaxed. The original ignores some courtyard checks, among others; the native reports list them. `checks/finding-register.csv` lists **every** baseline and candidate marker, including its type, items, identifiers and positions.

**Still open:** candidate DRC warnings include legacy footprint/library differences, silk legibility, seven isolated copper areas and two pre-existing dangling track markers. ERC still flags legacy off-grid/library/wire details; new power/bypass annotations are not an ERC warning cleanup. The 40 parity warnings consist of `REF**` board-only-looking entries (20 extra and 19 duplicate markers) and a U1 datasheet-field mismatch. Confirm these objects against the mechanical design and recover the original custom library before any manufacturing release. This batch did not do that library/assembly migration.

## Acceptance gate

1. Verify the actual RCA mating part, each IN/OUT connector and rail harness pin-for-pin. A 3-pin harness header is **not** a direct mate for the channel's 12-position electrical interface. Maintain a distinct RCA input return unless the chassis wiring explicitly calls for a bond elsewhere. Do not guess left/right from duplicated legacy `R_RCA` values.
2. Confirm rail voltage, maximum load, polarity and return using the actual supply and a meter; do not connect a module or loudspeakers during this check. On a suitable current-limited split DC bench supply, check idle current, rail sag, output DC and absence of oscillation before connecting an audio load.
3. Use an agreed harness and one #44 channel. Measure channel mapping, gain, headroom, noise/hum and crosstalk at stated frequencies/levels, and check stability with the intended output load/cable. Verify rear capacitor clearance and connector solderability. No hardware was measured in this audit.
