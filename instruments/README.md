# instruments/: shared instrument drivers and safety guards

One copy of each driver and guard, used by the scripts in every part folder. Created 3 Dec 2026 by Sofia
(with Claude), from copies that were spread over `envelope_detector/` and `comparator/`.

| File | What it is | Used by |
|---|---|---|
| `cgr201_termios.py` | Syscomp CGR-201 driver over the built-in `termios` (no pyserial): identify, EEPROM calibration, scope setup and capture, raw commands. Moved unchanged out of `envelope_detector/ed_sweep.py`. | `envelope_detector/ed_sweep.py`, `ed_capture.py`; `comparator/cgr_dc.py`, `cmp_sweep.py`, `cmp_points.py`, `cmp_snapshot.py`, `test_c_30nov/*` |
| `cgr_guard.py` | **The only way a script may set a CGR-201 generator level.** DC only, 0.10–3.00 V by each unit's own calibration, checked again right before sending; refuses a unit with no calibration. `send_offset()` for fast DC steps on a unit already put in DC mode. | the same comparator scripts |
| `cgr_dc_cal.json` | Per-unit DMM calibration (code → volts) of the CGR-201 generator outputs, by USB serial number: C2BKNPC and C2BJ0VL, 19 Nov 2026, Sofia. | `cgr_guard.py` |
| `ssa3021x.py` | Siglent SSA3021X spectrum analyzer over USB VISA: one complete single sweep per reading, trace read, and `tone()`, the strongest tone's frequency refined to a fraction of the point spacing. From the `Analyzer` class in `phase_detector_calibration/run_calibration.py` (10 Oct). Added 5 Dec 2026 (Sorin, with Claude). | `pd_opamp_fpga_adc/capture_vco_from_icepi_dac.py` |
| `wbsg1.py` | BG7TBL WB-SG1 signal generator over USB serial (9600 baud): CH1/CH2 frequency, outputs, ON/OFF modulation; every command is followed by a state read. Also a command line (`python3 wbsg1.py state`). | `comparator/test_c_30nov/cmp_ed.py` |

Allowed CGR-201 codes by the current calibration: C2BKNPC 2280–3739, C2BJ0VL 2215–3767 (`python3 comparator/cgr_dc.py --limits <serial>`).

**Not here (yet):** `sdr/pluto_cw.py` and `comparator/test_c_30nov/pluto_guard.py` (Pluto, two different limits, left as they
are until Sorin and Sofia decide); `vco_rise_time/cgr201.py` and `sds.py` (pyserial and Siglent drivers used by Emmy's
`comparator/cmp_cgr.py` and the VCO scripts).

## Using a driver from a part folder

```python
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "instruments"))
import cgr_guard
from cgr201_termios import CGR201
```

Add one more `".."` for a script one folder deeper (as in `comparator/test_c_30nov/`). Do not copy a driver into a
test folder: change it here, and check every script in the "Used by" column still runs (`--dry-run` or `--help`).

## Calibrating a new CGR-201 unit

The guard refuses a unit until `cgr_dc_cal.json` has its serial number: measure the Output BNC with a DMM at two codes
(board disconnected), and add an entry for that serial with `zero_code`, `mv_per_code` and a `measured` line (date, codes,
readings, who), like the two existing ones.
