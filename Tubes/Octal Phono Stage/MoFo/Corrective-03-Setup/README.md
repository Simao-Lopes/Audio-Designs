# MoFo · R03 / unpowered bias preset

**Silkscreen correction only. C · hardware HOLD.** [Original design](../MoFo.kicad_pcb) and [electrical R01 review](../Corrective-01-MoFo/) retained. No change to power limits or approval. [Editable KiCad](MoFo.kicad_pro) · [schematic](evidence/schematic.pdf) · [both revisions, same scale](evidence/compare.png).

![Component side and mirrored solder side](evidence/silk.png)

KiCad silk and mask layers with illustrative colours, drill holes and rounded background. Rear viewed from the solder side. These are review images, not fab artwork.

### Preset only — never adjust this revision live

1. Disconnect supply, source and load. Discharge stored energy safely and verify zero volts at the supply and across the capacitors before selecting resistance. Do not use the current range.
2. With the board unpowered, place the red Ω probe on **A (R6.1, ADJ)** and black COM on **B (R6.2, GND)**. These are existing solder joints on the same two nets as RV1.2 and RV1.3, spaced farther apart. Neither is a new test point or a current shunt.
3. Turn RV1 gently towards **minimum measured resistance**. Confirm that resistance varies and returns to a stable low minimum. Stop on erratic or unchanging readings. Do not force the stop. R6 shunts the track; the in-circuit reading is not the potentiometer rating. No fixed ohm tolerance or turn direction is assumed.
4. **Leave unpowered.** This only presets the divider. A low reading alone cannot prove wiper integrity, safe current or thermal operation. The simulated 1 A is not a hardware target. Refer to the [fault analysis](../Corrective-01-MoFo/).

- Front: component references in body outlines for placement, no overprinted values. Read the rear for servicing after population. Horizontal legends on both sides. Removed the rear slogan.
- J1 IN / J6 GND and J4 OUT / J3 GND are separate outlined pairs. The former IN− was **not** an inverted signal. J2 V+ and J5 0V are the supply connections. The 0V leader points to the square pad below L1; 0V and both GNDs share the same net.
- External L1 pair grouped independently from J5. C2 + toward Q1 source, − toward OUT. Both sides mark polarity. Q1 S/D/G markings are read from the rear; see [Vishay IRFP240](https://www.vishay.com/docs/91210/irfp240.pdf). R2 221 means 221 ohms. Rear service values are fixed artwork: revise if BOM changes.
- Compared board text excluding only silk fields and silk drawing objects, native pin maps, both mask plots and project files. Copper, zones, drills, routing and outline unchanged. KiCad 10.0.8, same legacy formats, settings and exclusions. R02 and R03 each: 0 ERC errors (40 grid warnings), 0 DRC errors saved and refilled (15 library mismatch warnings), no opens or parity findings. [Before](evidence/before/) · [After](evidence/candidate/). The inherited [geometry record](evidence/proof.json) compares the original to R01; R03 retains R02 geometry. Board minimum silk clearance is set to zero; check actual fab stroke, mask registration, edge clipping and populated access before manufacture.
- [Simulation](simulation/run.py) rerun with the original ngspice 46 proxy: all [CSV results](simulation/results/) identical. From simulation use `python run.py PATH_TO_NGSPICE_SHARED_LIBRARY` with NumPy 2 and Matplotlib 3. No new performance claims. Open low leg of RV1 can still overheat Q1; supply, thermal and shutdown protection need qualified independent review. No physical tests, fabrication or power approval.
