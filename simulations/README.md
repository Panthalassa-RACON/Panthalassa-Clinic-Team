# simulations/: LTspice and GNU Radio models of the racon

> ⚠️ **OUTDATED / TO REVIEW (9 Dec 2026).** Made before most bench tests and not rerun since. Don't take numbers for the PCB from here.

Made by Sorin (with Claude and GPT) on 12 Oct 2026, from the JACON drawing and datasheets, before most bench tests.

Several inputs no longer match what we measured. Nothing in the PCB notes depends on these models. They are still useful to see how the blocks fit together.

| Folder | What |
|---|---|
| `claude/01_jacon_system/` | LTspice model of every block, one `TEST` switch to pick what runs, 11 findings |
| `claude/02_delay_line_discriminator/` | The delay line and mixer alone, for several cable lengths |
| `claude/03_gnuradio_pluto/` | Pluto scripts to compare the delay line with the bench; holds only made-up example data |
| `gpt/` | A second, simpler model of the same chain |

## Where the models differ from the bench

Listed 9 Dec 2026 (Sofia, with Claude). Parameter names are from `claude/01_jacon_system/JACON_system.asc`.

| Input | In the model | What we have now | What it affects |
|---|---|---|---|
| PLL output at 8.3 GHz (`P_PLL`) | +3 dBm, assumed | about −16 dBm, **estimated** from a reading through the buffer, 31 Oct (LO buffer tab) | TEST 2 says the mixers get +10.3 dBm of the +10 dBm they need. With −16 dBm they would get about −8 dBm (calculated, not run), so about 18 dB too little. Also TEST 0, 3, 9, 10 |
| VCO tuning for 1.0 to 1.2 GHz (`VCO_V1`, `VCO_V2`) | 6 to 9.5 V, from the drawing | 4.8 to 7.8 V, measured 4 Oct | TEST 0, 8, 10. The op-amp scaling (`OPA_GAIN`, `VT_CENTER`) has to be worked out again |
| VCO output power (`P_VCO`) | +3 dBm | +4.8 to +7.4 dBm, measured 6 Oct | The high end is above the keying switch's +7 dBm limit |
| Keying switch isolation (`KEY_ISO`) | 40 dB | 31.8 dB at 1.1 GHz, measured 7 Dec | TEST 9: the "40 dB" Morse on/off ratio |
| Limiter (`LIM_PMAX`) | an Aaronia limiter, +17 dBm | Marki EVAL-HLM-20P: about +15 dBm at 9.4 GHz (from its datasheet); +16.1 dBm seen over the air on 25 Oct | TEST 1. The conclusion stands: keep a pad in front of the LNA |
| Limiting amplifier | 3 stages of 17 dB | on the bench since 19 Nov: 2 × ZX60-P103LN+, then 4 × ZX60-P162LN+ | TEST 5, 6 |
| Op-amp after the detector (`OPA_GBW`) | ADA4622-1 | bench stage built with an OPA2356, tested 4 to 6 Dec | TEST 7: the 760 ns settling is for the ADA4622-1 only, and was never measured |
| Detector offset and threshold (`ENV_OFS`, `VTH_DAC`) | 0 V offset, 15 mV threshold | the ADL5511 idles at about 1.14 V, so the threshold has to sit above that | TEST 4 |

**The delay line and phase detector are not compared here.** That is Sorin's work: use the bench results on the website's Phase detector tab
and in `phase_detector_calibration/`, not these models.

`gpt/` differs in the same way: its VCO needs 6 to 10 V for 1.0 to 1.2 GHz, and its LO is fixed at +10 dBm.

## If someone reruns them

Change the inputs above first, then redo the TEST 6 calibration (`PD_V0`, `OPA_GAIN`), then rerun TEST 0 to 10.

## Raw data

The LTspice `.raw` files (up to 235 MB each) are not in git; rerunning the model makes them again.
