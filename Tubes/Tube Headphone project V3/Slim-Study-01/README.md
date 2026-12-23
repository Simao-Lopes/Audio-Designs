# 6418 Slim · industrial design study 01

**Concept only.** Download [Slim.html](Slim.html) and open it locally with WebGL enabled. Drag to orbit, wheel to zoom. Six preset views. Three.js r170 is bundled with its MIT notice. [Editable scene](app.js) uses Three.js 0.170.0 and RoundedBoxGeometry; the interface is embedded in the HTML.

![Assembled](view0.png)
![Inside](view1.png)
![Exploded](view2.png)
![Collars](view3.png)
![Cell](view4.png)
![Rear](view5.png)

## Assembly intent, not build instructions

- Target printed shell 148 × 58 × 27 mm excluding projections. Ribbed sides, twin guarded windows, slotted rear and separate battery access. The gold knob and jack trims represent hardware, not printed moving parts.
- A single proposed L-shaped board seats in the lower tray. Front jacks flank the volume control. The narrow end beside the cell carries power electronics and rear USB-C. **Not a render of [R04](../Corrective-04-Portable/)**: its 96 × 82 mm PCB cannot fit. This needs new placement, routing and verification. Component sizes, locations and population are illustrative; board area, lead bends, removal paths, fasteners, venting, wall cutouts, contacts and hatch retention are not validated CAD. No STL or printing release.
- Seat each horizontal tube on two silicone collars in printed saddles. Keep the glass free of rigid contact, support the body independently of the leads and provide a compliant keeper for inversion. Test vibration and tap response with dummy loads. The [Oatley build](https://diyaudioprojects.com/Tubes/6418-Tube-Preamp-Headphone-Kit/) reports rubber grommets, not validation of this support or its dimensions.
- One illustrative removable 18650 bay with pull ribbon. The intended sliding lid is shown lifted for clarity. No cell approved. R04 expects a protected pack with an NTC, not loose cells. No bare-cell adapter, charging or connection to R04. Verify cell identity, chemistry, dimensions, condition and ratings; require a rated holder, reverse insertion protection, short/overcurrent and over/undervoltage protection, contact temperature sensing and independent qualified Li-ion/thermal review before any battery use. Do not rely on the printed shell for electrical protection.
