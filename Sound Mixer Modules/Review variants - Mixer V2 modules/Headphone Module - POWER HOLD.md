# #35 solid-state Headphone Module — hold before power

**No correction variant released.** The connector pin numbers match the intended mixer module family, but the power circuit does not provide a DC path to the op-amp rails. This is not a DRC waiver or a layout-only optimization.

## Evidence from the working files

- `Sound Mixer Modules/Headphone Module/Headphone Module.kicad_sch` → native exported XML: `V+` from J1.1 reaches U5.3 (input); `V−` from J1.2 reaches U6.2 (input). U5.1 (output) connects only to C21.1; C21.2 is `VCC`. U6.3 (output) connects only to C22.1; C22.2 is `VEE`. C21/C22 are **2.2 µF capacitors, in series**, not shunt bypass. `VCC`/`VEE` feed all three op amps. The PCB pad/track assignments mirror the split nets. Capacitors pass no steady-state DC, and no parallel DC jumper is present in the exported schematic. Do not power an unmodified board on the assumption the rails are regulated.
- U5 `L78L10_SOT89` and U6 `L79L12_SOT89` indicate nominal **+10 V / −12 V** outputs, not a matched pair. The assigned SOT-89 pin functions match [ST L78L Rev. 30, §2](https://www.st.com/resource/en/datasheet/l78l.pdf) and [ST L79L Rev. 19, §2](https://www.st.com/resource/en/datasheet/l79l.pdf). The L79L12 table specifies load/line regulation under conditions including a negative input reaching −14.5 V or more negative; its typical dropout value is not a design guarantee. A host whose negative rail is only −12 V cannot be assumed to provide regulated −12 V here.
- Other saved findings: two clearance markers between the C19 feedback trace and C16-side via (0.1675/0.1684 mm vs 0.200 mm); D1's 0201 hand-solder lands are 0.1800 mm apart vs 0.200 mm; plus a dangling schematic `R_IN` label. Remaining layout changes can be done with, rather than ahead of, the power-section correction.

## Decision before rerouting

Confirm the **host supply minimum/nominal/maximum for each rail under load**, and the **lowest intended headphone impedance (or line-output-only duty)**. Then choose regulated local rails with enough guaranteed headroom or a properly filtered host feed, connect DC directly to the chosen rail nets and place regulator capacitors from rail to ground per the exact MPN. Review startup sequencing, rail ripple, heat and output stability with dummy loads. The [TI OPA1656](https://www.ti.com/lit/gpn/OPA1656) and [OPA1678](https://www.ti.com/lit/gpn/OPA1678) headphone examples include an output buffer; these do not validate the legacy arrangement across unspecified loads.
