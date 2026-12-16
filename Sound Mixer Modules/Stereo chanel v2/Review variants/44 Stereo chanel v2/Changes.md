# #44 — Stereo chanel v2 · review candidate

**Status: awaiting your review. Not a fabrication package.** Open `candidate/Stereo chanel v2.kicad_pro` in KiCad 10. The original checkout was not edited. The candidate PCB was saved in KiCad 10 board format; the project settings file was restored byte-for-byte, and the edited schematic retains its legacy format version.

## What changed and why

| Problem | Correction | Verification |
|---|---|---|
| The long F.Cu `R_INPUT` trace passed too close to U1.1. U1.8 is on the same constrained corridor, so fixing only the marked point would leave a second close pass. Original U1.1 clearance was 0.126 mm vs the 0.200 mm design rule. | Retained the original centreline and 0.508 mm width elsewhere; used a 0.30 mm segment over U1 at X = 117.09 mm, Y = 78.50–90.70 mm in PCB coordinates. No net, outline or connector move. | No clearance error remains in the candidate. Narrowing here is specific to this signal route, not a change to the project rules. |
| The RV3 front courtyard overlapped four 10 kΩ resistors, R17–R20. | Kept RV3 and its shaft location unchanged. Relocated and rerouted R17–R20 to B.Cu with the same footprints, values and net connections. Reused the existing signal via for R17.2 and removed the redundant front stub. | All four original courtyard errors gone, with zero unconnected items. Verify physical rear clearance to enclosure, any stacking board and hardware. |
| No local rail bypass capacitors at U1/U2. | Added C7 (U1 VCC), C8 (U1 VEE), C9 (U2 VCC) and C10 (U2 VEE), 100 nF nonpolar 0805, on F.Cu opposite the sockets. Each rail tap goes to its respective supply pin; returns route back to GND from each local area. | Schematic and PCB agree on all eight pads; no missing connections. [TI NE5532 Rev. K](https://www.ti.com/lit/ds/symlink/ne5532.pdf) pin table and Layout specifies 0.1 µF ceramic bypass at each supply. Rail connections are short; some ground paths, especially C8, wind around existing rear routing. This is a constrained retrofit, not a ground-plane redesign or a measured noise improvement. Exact capacitor MPN/rating is pending actual rail voltage. |
| The external power rails/return generated three ERC errors; several legacy PCB-generated net names differed from the current schematic export. | Added explicit schematic PWR_FLAG markers to VCC, VEE and GND, and a note stating these are externally supplied. Matched legacy PCB nets by schematic pin membership. Original audio gain network and connector pad functions were unchanged. | ERC errors gone. Exported schematic netlist verifies unchanged connectivity of all existing electrical pins after excluding new bypass/flag parts. |

### Placement changes (millimetres, KiCad board coordinates)

| Ref | Original, F.Cu | Candidate, B.Cu |
|---|---:|---:|
| R17 | 98.195201, 47.445 | 98.00, 51.25 |
| R18 | 111.300, 47.445 | 109.00, 53.00 |
| R19 | 98.195201, 44.950 | 97.40, 41.25 |
| R20 | 111.300, 44.950 | 110.00, 41.25 |

Compared native boards: no existing footprint placements changed other than the four above, and Edge.Cuts are identical. Added 4 capacitor footprints, 40 track segments and 11 vias; removed one stub and shortened one original segment. Most of the new vias are the front-to-back resistor reconnections plus local GND connections for the bypass capacitors.

## Checks (errors / warnings)

| Check | Original | Candidate |
|---|---:|---:|
| DRC, including missing connections | 5 / 36 | 0 / 38 |
| Unconnected items (included above) | 0 | 0 |
| Schematic ERC | 3 / 176 | 0 / 186 |
| PCB–schematic parity warnings | 55 | 9 |

No rules/exclusions were added or relaxed. The reports enumerate the original disabled checks. Remaining DRC warnings include library mismatches, silk issues and one pre-existing dangling-track marker. ERC warnings are mostly old off-grid coordinates and library differences (some new schematic annotations add warnings in this grid). Remaining parity warnings are the four `REF**` extra-footprint markers, three duplicate markers for them, and U1/U2 datasheet-field text differences. Confirm mechanical footprints, BOM and custom part libraries before fabrication. `checks/finding-register.csv` lists **every** baseline and candidate marker with identifiers and coordinates.

## Acceptance gate

- **J1 electrical map needs a custom/verified harness:** pins 1/2 = VCC/VEE; 3/9/12 = GND; 7/8 = left/right input; 10/11 = left/right output; 4–6 unused. J2 is the dummy connector. This is an electrical pin-number map, **not** a claim about a standard 24-contact numbering convention: repeated pad numbers in the custom footprint need to be verified on the actual mating connector. Compare with the backplane's separate Power/IN/OUT headers and measure continuity before power.
- Confirm usable split rails and part ratings from the actual supply and exact op-amp variant. Use current-limited bench power and check idle current, DC, rail ripple at both op amps, and any oscillation before applying a signal. Then measure gain, headroom, noise/hum and channel crosstalk in the intended assembly. If the long return/trace geometry remains a noise issue, use those measurements to justify a broader layout revision. No bench measurements were performed.
