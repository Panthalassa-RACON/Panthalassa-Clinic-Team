# pd_opamp_fpga_adc: part-specific bench safety

- **CGR-201 exception (Sorin, 4 Dec 2026; see `REPO-STATUS.md`):** here, and only here, the CGR-201 may drive the OPA2356
  stage input directly from −0.35 to +0.40 V, only through `cgr201_dc_windows.py` (DC only, per-unit calibration from
  `instruments/cgr_dc_cal.json`, checked before every send). Everywhere else the team rule and `instruments/cgr_guard.py` hold.
  - Why: the phase detector output this stage takes swings −62 to +120 mV (pad10hfp2, 1130–1330 MHz), so a test needs
    negative inputs. The stage on ±2.55 V is linear for about −0.10 to +0.16 V and its input is safe from −2.6 to +1.0 V.
- The Pluto must not be wired to the stage input during DC tests: on 4 Dec its connection (even with TX off) put
  rail-to-rail spikes about every 20 µs on the output.
- Supplies: E3630A ±20 V outputs set to ±2.50 V (measured ±2.55 V). Never above ±3.5 V (OPA2356: 7.5 V total absolute maximum).
