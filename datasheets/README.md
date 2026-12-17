# Datasheets: what we have and what is missing

Checked 9 Dec 2026 (Sofia, with Claude) against the JACON drawing (`documentation/racon_draft_design01b_drawing.pdf`), the
site's schematic and the parts used on the bench. Save new PDFs in this folder, named by part number (`ADL5511.pdf`). 21 PDFs added later on 9 Dec.

## TODO: download

- [ ] ADA4622-1 Rev. G. We have Rev. F (it covers -1, -2 and -4); Analog Devices has a newer one.
- [ ] Anything on the AliExpress ADF5355 box we use. `EV-ADF5355SD1Z_user_guide_UG-802.pdf` is for Analog Devices' own board.
- [ ] Horn antenna (unmarked) and the DeepAce R120 Vivaldi. Find the horn's exact model first.

## TODO: check

- [ ] Which Icepi Zero version we have: the schematic here is v1.3.
- [ ] The drawing says ADCMP600 (we test the ADCMP604), calls the ADA4622-1 a dual op-amp (check the suffix), and does not show
  the OPA2356 or the AD9280/AD9708 module. Its VCO tuning (6 to 9.5 V) is also out of date: we measured 4.8 to 7.8 V.

## TODO: choose the part first

- [ ] Power amp: the drawing lists options, none chosen.
- [ ] DAC for the comparator level: the drawing says only "nanoDAC series".
- [ ] PCB versions of the parts in connectorized boxes (the ZX60, ZX05, ZX10, ZFRSC and VHF parts). Choose a surface-mount
  part for each, then get its datasheet. The drawing suggests GALI-52+ / ERA-33SM+ for the limiting amplifier only.

## Have

| Block | PDF |
|---|---|
| LNA | `ZX60-5123LN+` |
| RX and TX mixers | `ZX05-14LH-S+` |
| IF amp, limiting amp | `ZX60-P103LN+`, `ZX60-P162LN+`, `ZX60-2534MA+` |
| IF and delay-line splitters | `ZFRSC-42-S+` (Rev. E). The label on our splitter says ZFRSC-42-S+ (bench photo, 5 Dec). It replaced the older `ZFRSC-42+` sheet (Rev. D, same numbers) on 9 Dec |
| LO splitter | `ZX10-2-1252-S+` |
| LO buffer | `ZX60-14012L-S+` |
| Phase detector | `ZX05-30W-S+` |
| Image filter | `VHF-8400+` |
| VCO | `CVCO55BE-0800-1600` (chip); board: `CEVAL-055` |
| Power limiter | `HLM-20PSM`; board: `EVAL-HLM-20P` |
| Envelope detector | `ADL5511` (Rev. E); board: `ADL5511-EVALZ_user_guide_UG-312` |
| Comparator | `ADCMP604` (Rev. C). Analog Devices lists no guide for our EVAL-ADCMP604BKSZ board |
| Keying switch | `ADG901` (Rev. D); board: `EVAL-ADG901EBZ_user_guide_UG-676`; `ADG901_faq_AN-952` |
| PLL LO | `ADF5355` (Rev. D); Analog Devices' board, not ours: `EV-ADF5355SD1Z_user_guide_UG-802` |
| Sample and hold | `ADG1211` (Rev. D), `ADA4622-1` (Rev. F) |
| Phase detector stage to the ADC | `OPA2356` (SBOS212A) |
| ADC and DAC module | `AD9280`, `AD9708`; board: `AD9708-EB_user_guide_AN-420`; `IcepiZero_AD9280_AD9708_adapter_schematic` |
| FPGA | `icepi_zero_v1.3_schematic`, `ECP5`, `ECP5_hardware_checklist`, `ECP5_sysIO_usage_guide` |
| Bench only | `VLM-33-S+` (limiter), `CGR201` (instrument) |

## Added 10 Dec 2026 (Sorin's Claude, at Sorin's request)

| Block | PDF |
|---|---|
| The racon we copy | `SeaBeacon2_System6` (Tideland SeaBeacon 2 System 6, datasheet of 14 Jul 2026; Sorin's download). An older copy (Sep 2022) is on the clinic computer in `documentation/racon_docs/` (git-ignored) |
| Power limiter option in the drawing | `FMLM2013` (Fairview, active, not chosen) |

Racon standards (ITU-R M.824-4, IMO A.615(15), NAVSAC 16-01) are in `documentation/standards/`.

Parts named in the drawing (`documentation/racon_draft_design01b_drawing.pdf`) that had no datasheet here; Sorin downloaded
them on 10 Dec (the makers' sites refuse automated downloads):

| Block in the drawing | PDF |
|---|---|
| RX/TX mixer option | `ZX05-14-S+` |
| LO buffer option | `ZX60-183-S+` |
| Phase detector option | `ZX05-C24LH-S+`; `ADL5380` (rejected in the drawing: too slow) |
| IF amp option | `ADL5610` |
| Limiting amp on the PCB | `GALI-52+`, `ERA-33SM+` |
| Delay-line splitter option (Wilkinson) | `ZX10-2-12-S+`, `ZX10-2-20-S+` |
| Comparator named in the drawing (we test the ADCMP604) | `ADCMP600` (ADCMP600/601/602, Rev. A) |
| Power amp options | `ZVE-143-S+`, `ZVA-183G-S+`, `ZVA-183A-S+`, `ADPA9002` |
| VCO, old option (end of life) | `ROS-1500+` |
| Sample and hold | `ADA4622-1_revG` (Rev. G, the newest; Rev. F stays as `ADA4622-1`) |

Not downloaded: Pasternack `PE80L2006`, `PE8035` (limiter options, not chosen).

There is no raw data here. This is the only datasheet folder. The copies in `documentation/datasheets/` were removed on 9 Dec 2026, after a byte-for-byte check.
