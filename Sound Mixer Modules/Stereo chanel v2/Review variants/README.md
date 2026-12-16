# Mixer V2 correction variants

These variants are separate from the legacy Main Board and Stereo chanel v2 sources. Open each variant's `candidate/*.kicad_pro` in KiCad 10. The KiCad 10 PCB format applies to these variants only. Each project has a `Changes.md`, an annotated before/after image and a check-count summary. Full marker reports and geometry evidence remain in the local review bundles.

- [#43 V2 Main Board](43%20Main%20Board/Changes.md) · [before/after](43%20Main%20Board/images/before-after.png)
- [#44 V2 Stereo Channel](44%20Stereo%20chanel%20v2/Changes.md) · [before/after](44%20Stereo%20chanel%20v2/images/before-after.png)

KiCad 10.0.8 reported zero DRC errors, zero unconnected items and zero ERC errors for both variants, under unchanged project settings. Warnings remain. These files are not cleared for fabrication; verify harness pinout, actual RCA parts, assembly clearance, and bench behavior first.
