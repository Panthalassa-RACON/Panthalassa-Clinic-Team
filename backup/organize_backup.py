"""File every Panthalassa file from the clinic folder into the backup drive, sorted by category, not by date.

  python organize_backup.py "D:\\Panthalassa Backup"            # copy (incremental: unchanged files are skipped)
  python organize_backup.py "D:\\Panthalassa Backup" --dry      # only print where everything would go and what is unplaced

Layout:  data\\<system>\\<test>\\  (data, raw subfolders, plots\\, analysis\\, TEST_DESCRIPTION.txt, <csv>_DESCRIPTION.txt)
         code\\ (original layout)  notes\\<topic>\\  datasheets\\  administrative\\  backups\\  MAP.csv
Rules are tried in order; the first regex that matches a file's path (relative to the clinic folder, forward slashes) files it.
Destinations may use {name} (file name), {rest} (the path after the match, or the file name), {g1} {g2} (regex groups), {rel} (whole path).
Anything with no rule goes to data\\unsorted\\<original path> (or notes\\general) so nothing is ever left out.
Byte-identical files are copied once; MAP.csv lists every original path and where its bytes are on the backup."""
import ast
import csv
import hashlib
import os
import re
import shutil
import sys
from pathlib import Path

from descriptions import DESC

CLINIC = Path(__file__).resolve().parents[2]
SKIP_DIRS = {"racon_raw_9nov", "chaos_scope", "__pycache__", "node_modules", ".pytest_cache"}   # racon_raw_9nov: byte-identical copy of C:\racon_raw
DATA = {".csv", ".npy", ".npz", ".json", ".c64", ".s1p", ".s2p", ".mat", ".log", ".txt", ".trc", ".dat", ".bin"}
IMG = {".png", ".jpg", ".jpeg", ".gif", ".bmp", ".webp"}
CODE = {".py", ".m", ".dll", ".lib", ".sh", ".ps1", ".bat", ".grc", ".ipynb", ".tcl", ".v", ".sv", ".c", ".h", ".ino", ".asc", ".plt", ".toml", ".cfg", ".ini", ".yml", ".yaml"}

PD, CL, RT = "^claude/phase_detector_calibration/", "^claude/radar_test/racon/", "^claude/radar_test/"
P, F, R, RC = "data/phase_detector/", "data/furuno_radar/", "data/racon/", "data/racon/recordings_9nov/"
RULES = [  # (regex, destination under the backup, description key)
    (r"^claude/\.git/", "code/git_history/{rest}", None),
    (r"^claude/site_backups/|^backups/", "backups/{rel}", None),
    (r"/site/img/", "notes/website_source/img/{name}", None),
    (r"(^|/)datasheets?/.*\.pdf$|/site/parts/.*\.pdf$", "datasheets/{name}", None),
    (r"opamp.*\.xlsx$", "administrative/{name}", None),
    (PD + r"lut_mixer_alone\.", "data/look_up_tables/mixer_alone/{name}", "lut_mixer_alone"),
    (PD + r"lut_p162x4_mixer\.", "data/look_up_tables/p162x4_amps_and_mixer/{name}", "lut_p162x4"),
    (PD + r"amp_chain/", P + "amplifier_chain_alone/frequency_sweep_18nov/raw_iq/{rest}", "amp_sweep"),
    (PD + r"amp_chain_18nov\.", P + "amplifier_chain_alone/frequency_sweep_18nov/{name}", "amp_sweep"),
    (PD + r"amp_ramp/", P + "amplifier_chain_alone/power_ramp_18nov/raw_iq/{rest}", "amp_ramp"),
    (PD + r"amp_ramp(_vs_freq)?_18nov\.", P + "amplifier_chain_alone/power_ramp_18nov/{name}", "amp_ramp"),
    (PD + r"(pd_dither_14nov|pd_fine_14nov|if_toneoff_spectrum_14nov|pd_eq_18nov\.log)",P + "delay_line_sweeps/configurations_14-18nov/{name}", "pd_dither"),
    (PD + r"pd_overnight_13nov", P + "delay_line_sweeps/overnight_13-14nov/{name}", "pd_overnight"),
    (PD + r"(pd_cable_13nov|pd_kitty_13nov)", P + "delay_line_sweeps/cable_test_13nov/{name}", "pd_cable13"),
    (PD + r"pluto_calibration_1nov", P + "three_amp_P103LN_setup_1nov/level_calibration/{name}", "pd_3amp"),
    (PD + r"(pluto_explore|pluto_power_freq_map)", P + "three_amp_P103LN_setup_1nov/explore_passes/{name}", "pd_3amp"),
    (PD + r"pluto_map_runs_1nov", P + "three_amp_P103LN_setup_1nov/map_runs/{name}", "pd_3amp"),
    (PD + r"pluto_leak", P + "three_amp_P103LN_setup_1nov/pluto_leak_at_IF/{name}", "pd_3amp"),
    (PD + r"pluto_full_range_1nov", P + "three_amp_P103LN_setup_1nov/full_range_50-6000MHz/{name}", "pd_3amp"),
    (PD + r"furuno_detector_1nov_[a-z_]*\.png$", P + "with_furuno_radar_1nov/plots/{name}", "pd_furuno"),
    (PD + r"pd_ifs_vs_long_15nov", P + "delay_line_sweeps/configurations_14-18nov/plots/{name}", "pd_dither"),
    (PD + r"(GOOD_|BAD_open_stub|COMPARISON_good|[a-z_]*tee_terminated_10oct|vco_mixer_and_power_vs_frequency_open|vco_frequency_and_mixer_output_tee_terminated_vs_open|vco_frequency_vs_tuning_voltage_run3)", P + "{name}", None),
    (PD + r"tone_off_p162x4", P + "delay_line_sweeps/first_setup_cable_C_1nov/{name}", "pd_1nov"),
    (RT + r"(plots/|pulse_wiggles_raw|radar_power_table|radar_signal_table)", F + "analysis_across_captures_25oct/{name}", "radar_analysis"),
    (PD + r"make_plots_watch\.log$|/site/stars\.json$", "code/tool_logs_and_state/{name}", None),
    (PD + r"(p162x4_|BAD_amps_off_p162x4)", P + "delay_line_sweeps/first_setup_cable_C_1nov/{name}", "pd_1nov"),
    (PD + r"(phase_detector_calibration(_run\d[^/]*)?\.csv$|run_log(_run2|_run3)?\.txt$)", P + "vco_tuning_calibration_10oct/{name}", "pd_vco_cal"),
    (PD + r"(partial_open_tee_stub|run_log_open_tee_stub)", P + "open_tee_stub_10oct/{name}", "pd_tee"),
    (PD + r"step_response/", P + "vco_step_response_10oct/{rest}", "pd_step"),
    (PD + r"run_log_step_response", P + "vco_step_response_10oct/{name}", "pd_step"),
    (PD + r"deconvolution/", P + "vco_step_response_10oct/analysis/{rest}", "pd_step"),
    (PD + r"noise/", P + "output_noise_10oct/bench_supply/{rest}", "pd_noise"),
    (PD + r"run_log_noise\.txt", P + "output_noise_10oct/bench_supply/{name}", "pd_noise"),
    (PD + r"noise_cleanDC/", P + "output_noise_10oct/clean_DC_supply/{rest}", "pd_noise"),
    (PD + r"run_log_noise_cleanDC", P + "output_noise_10oct/clean_DC_supply/{name}", "pd_noise"),
    (PD + r"drift/", P + "drift_oct/{rest}", "pd_drift"),
    (PD + r"((BAD_)?furuno_detector_1nov[^/]*)/", P + "with_furuno_radar_1nov/{g1}/{rest}", "pd_furuno"),
    (r"^(claude/)?data/Phase Detector Test|^claude/phase_detector_calibration/first_test_16sep/", P + "first_hand_test_16sep/{name}", "pd_hand"),
    (r"^claude/pluto_characterization/overnight", "data/pluto_sdr/overnight_13oct/{name}", "pluto_night"),
    (r"^claude/pluto_characterization/", "data/pluto_sdr/characterization_12-13oct/{rest}", "pluto_char"),
    (RT + r"(pulses_2026[^/]*)/", F + "pulse_captures_25oct/{g1}/{rest}", "radar_pulses"),
    (RT + r"(spectra_2026[^/]*)/", F + "spectra_25oct/{g1}/{rest}", "radar_spectra"),
    (RT + r"scans/", F + "spectrum_scans_25oct/{rest}", "radar_scans"),
    (RT + r"(raw_2026|limiter_in_13ft)", F + "raw_iq_25oct/{name}", "radar_raw"),
    (RT + r"monitor_", F + "monitor_25oct/{name}", "radar_monitor"),
    (RT + r"spike_screens/", F + "receive_chain_tests_31oct-1nov/{name}", "rx_chain"),
    (r"^(claude/)?data/Furino Characterization/|^claude/(data|radar_test)/furuno_characterization/", F + "spike_exports/{name}", "spike_exports"),
    (RT + r"vna/", "data/vna/exports_31oct/{rest}", "vna"),
    (CL + r"data/(raw|stats|proc)_(\d{8}_\d{6})", RC + "{g2}/analysis/{name}", "racon_rec"),
    (CL + r"raw_meta/", RC + "_meta_copies/{name}", "racon_rec"),
    (CL + r"data/(survey_[^/]*)/", R + "spectrum_surveys_9nov/{g1}/{rest}", "racon_survey"),
    (CL + r"data/((seg|stream)_[a-z_0-9]*?_\d{8}_\d{6})", R + "segmented_and_stream_captures_9nov/{g1}/{name}", "racon_seg"),
    (CL + r"data/stats_seg_", R + "segmented_and_stream_captures_9nov/seg_horn_racon_250M_20261109_222441/analysis/{name}", "racon_seg"),
    (CL + r"data/synthetic", R + "synthetic_test_data/{name}", "racon_synth"),
    (CL + r"data/", R + "statistics_9nov/{name}", "racon_stats"),
    (r"^claude/envelope_detector/data/ed_sweep", "data/envelope_detector/level_sweeps/{name}", "ed"),
    (r"^claude/envelope_detector/data/ed_pulse", "data/envelope_detector/pulse_response/{name}", "ed"),
    (r"^claude/envelope_detector/data/ed_capture", "data/envelope_detector/raw_captures/{name}", "ed"),
    (r"^claude/measurements/vco/|^(claude/)?data/VCO tests|^claude/vco/(VCO_|vco_hand_readings|plot_vco_accuracy)", "data/vco/absolute_accuracy_4oct/{name}", "vco_acc"),
    (r"^claude/vco_rise_time/data/static_tuning", "data/vco/static_tuning_10oct/{name}", "vco_static"),
    (r"^claude/vco_rise_time/data/", "data/vco/rise_time_10oct/{rest}", "vco_rise"),
    (r"^claude/lo_buffer_test/", "data/lo_buffer_amp/gain_and_compression_12oct/{name}", "lobuf"),
    (r"^claude/adf5355/", "data/adf5355_synthesizer/{rest}", "adf"),
    (r"^claude/simulations/", "data/simulations/{rest}", "sim"),
    (r"^ltspice_filter_demo/", "data/simulations/ltspice_filter_demo/{rest}", "sim"),
    (r"^claude/data/Phase_Detector_Test", P + "first_hand_test_16sep/{name}", "pd_hand"),
    (r"^claude/data/VCO_tests", "data/vco/absolute_accuracy_4oct/{name}", "vco_acc"),
    (r"^claude/envelope_detector/data/ed_band_edges", "data/envelope_detector/level_sweeps/{name}", "ed"),
    (r"^claude/envelope_detector/data/ed_ripple_and_pulse", "data/envelope_detector/raw_captures/{name}", "ed"),
    (CL + r"plots/(raw|stats|seg_radar)_(\d{8}_\d{6})", RC + "{g2}/plots/{name}", "racon_rec"),
    (CL + r"plots/stats_seg_horn", R + "segmented_and_stream_captures_9nov/seg_horn_racon_250M_20261109_222441/plots/{name}", "racon_seg"),
    (CL + r"plots/", R + "statistics_9nov/plots/{name}", "racon_stats"),
    (r"^claude/racon_raw_md5\.csv|^racon_backup_robocopy\.log", RC + "{name}", "racon_rec"),
    (r"^claude/docs/", "notes/website_published/{rest}", None),
    (r"^claude/(JACON_notes_backup|FILE_LOCATIONS)\.html$", "{name}", None),
    (r"^claude/review/", "notes/review/{rest}", None),
    (r"^claude/animations/", "notes/presentations/animations/{rest}", None),
    (r"^claude/backup/(dry\.txt|organize_run\.log)$", "code/tool_logs_and_state/{name}", None),
    (r"Phase detector calibration.*\.docx$", "notes/phase_detector/{name}", None),
    (r"VCO step response.*\.docx$", "notes/vco/{name}", None),
    (r"racon_draft_design.*\.pdf$", "notes/racon/{name}", None),
    (r"(^|/)documentation/", "notes/documentation/{rest}", None),
    (r"(^|/)cad/", "notes/cad/{rest}", None),
    (r"^(CLAUDE\.md|claude/README\.md|claude/\.gitignore|\.claude/)", "code/project_settings_and_readme/{rel}", None),
]
KIND = {".py": "python", ".sh": "bash", ".ps1": "powershell", ".bat": "batch", ".m": "matlab", ".grc": "gnuradio_flowgraphs", ".ipynb": "jupyter",
        ".asc": "ltspice", ".plt": "ltspice", ".dll": "instrument_libraries", ".lib": "instrument_libraries", ".tcl": "tcl",
        ".v": "verilog", ".sv": "verilog", ".c": "c", ".h": "c", ".ino": "arduino", ".toml": "config", ".cfg": "config", ".ini": "config", ".yml": "config", ".yaml": "config"}
# vague names from Oct, renamed on the backup to say what they show ("GOOD" = tee terminated, "BAD" = open, unterminated tee stub; see the plot legends)
RENAME = {"GOOD_mixer_voltage_vs_frequency.png": "vco_tuning_calibration_10oct/plots/mixer_voltage_vs_frequency_tee_terminated_10oct.png",
          "GOOD_mixer_voltage_vs_vt.png": "vco_tuning_calibration_10oct/plots/mixer_voltage_vs_tuning_voltage_tee_terminated_10oct.png",
          "GOOD_power_at_analyzer_vs_frequency.png": "vco_tuning_calibration_10oct/plots/power_at_spectrum_analyzer_vs_frequency_tee_terminated_10oct.png",
          "GOOD_power_repeatability.png": "vco_tuning_calibration_10oct/plots/power_repeatability_tee_terminated_10oct.png",
          "BAD_open_stub_partial_sweep.png": "open_tee_stub_10oct/plots/vco_mixer_and_power_vs_frequency_open_unterminated_tee_stub_partial_15_points_10oct.png",
          "COMPARISON_good_vs_bad_setup.png": "plots_across_tests/vco_frequency_and_mixer_output_tee_terminated_vs_open_tee_stub_0-0.7V_10oct.png",
          "mixer_voltage_vs_frequency_tee_terminated_10oct.png": "vco_tuning_calibration_10oct/plots/mixer_voltage_vs_frequency_tee_terminated_10oct.png",
          "mixer_voltage_vs_tuning_voltage_tee_terminated_10oct.png": "vco_tuning_calibration_10oct/plots/mixer_voltage_vs_tuning_voltage_tee_terminated_10oct.png",
          "power_at_spectrum_analyzer_vs_frequency_tee_terminated_10oct.png": "vco_tuning_calibration_10oct/plots/power_at_spectrum_analyzer_vs_frequency_tee_terminated_10oct.png",
          "power_repeatability_tee_terminated_10oct.png": "vco_tuning_calibration_10oct/plots/power_repeatability_tee_terminated_10oct.png",
          "vco_mixer_and_power_vs_frequency_open_unterminated_tee_stub_partial_15_points_10oct.png": "open_tee_stub_10oct/plots/vco_mixer_and_power_vs_frequency_open_unterminated_tee_stub_partial_15_points_10oct.png",
          "vco_frequency_and_mixer_output_tee_terminated_vs_open_tee_stub_0_to_0p7v_10oct.png": "plots_across_tests/vco_frequency_and_mixer_output_tee_terminated_vs_open_tee_stub_0-0.7V_10oct.png"}  # new names (9 Dec 2026) go to the same places

TOPIC = [("claude/radar_test/racon", "racon"), ("claude/radar_test", "furuno_radar"), ("claude/phase_detector_calibration/site", "website_source"),
         ("claude/phase_detector_calibration", "phase_detector"), ("claude/pluto_characterization", "pluto_sdr"), ("claude/envelope_detector", "envelope_detector"),
         ("claude/vco_rise_time", "vco"), ("claude/docs", "website_published"), ("claude/documentation", "documentation"), ("claude/presentations", "presentations"),
         ("presentations", "presentations"), ("claude/cad", "cad"), ("cad", "cad"), ("claude/adf5355", "adf5355_synthesizer"), ("", "general")]


def place(rel, ext):
    """(destination relative to the backup, description key or None) for one clinic-relative path."""
    for rx, dst, key in RULES:
        m = re.search(rx, rel)
        if not m or (dst.startswith("data/") and ext in CODE):
            continue
        if rel.rsplit("/", 1)[-1] in RENAME and dst == P + "{name}":
            return P + RENAME[rel.rsplit("/", 1)[-1]], ("pd_vco_cal" if "GOOD" in rel or "tee_terminated_10oct" in rel and "open" not in rel else "pd_tee")
        g = m.groups() + ("", "")
        d = dst.format(rel=rel, name=rel.rsplit("/", 1)[-1], rest=rel[m.end():] or rel.rsplit("/", 1)[-1], g1=g[0], g2=g[1])
        if ext in IMG and d.startswith("data/") and "/plots/" not in d and not d.startswith((F + "receive_chain", "data/adf5355")):
            d = d.rsplit("/", 1)[0] + "/plots/" + d.rsplit("/", 1)[1]
        return d, key
    if ext in CODE:
        return f"code/{KIND.get(ext, 'other')}/" + rel.removeprefix("claude/"), None
    if ext in DATA:
        return "data/unsorted/" + rel, None
    if ext in IMG:
        return "data/unsorted_plots/" + rel, None
    topic = next(t for pre, t in TOPIC if rel.startswith(pre))
    return (f"notes/{topic}/" + rel.rsplit("/", 1)[-1]) if topic != "general" else "notes/general/" + rel, None


def test_folder(d):
    """The test folder a filed path belongs to (strip plots/, analysis/, raw_iq/ and deeper)."""
    parts = d.split("/")
    for cut in ("plots", "analysis", "raw_iq"):
        if cut in parts:
            return "/".join(parts[:parts.index(cut)])
    return "/".join(parts[:-1])


def plot_homes():
    """For images no rule places: the test folder(s) whose data the drawing script reads. One test: <test>/plots.
    Several: <their common parent>/plots_across_tests. None: left in data/unsorted_plots."""
    scripts_using(["x"])
    homes = {}
    for q, rel in walk():
        e = q.suffix.lower()
        if e not in IMG or not place(rel, e)[0].startswith("data/unsorted_plots"):
            continue
        tests = set()
        for s, t in PY:
            if q.name in t or (len(q.stem) > 10 and q.stem in t):
                for lit in re.findall(r"[\"']([^\"'\n]+\.(?:csv|npz|log))[\"']", t):
                    d, k = place(f"{s.relative_to(CLINIC).parent.as_posix()}/{lit}", Path(lit).suffix)
                    if k:
                        tests.add(test_folder(d))
        if len(tests) == 1:
            homes[rel] = tests.pop() + "/plots/" + q.name
        elif tests:
            common = os.path.commonpath(sorted(tests)).replace("\\", "/")
            homes[rel] = common + "/plots_across_tests/" + q.name
    return homes


def md5(p):
    m = hashlib.md5()
    with open(p, "rb") as f:
        while b := f.read(1 << 24):
            m.update(b)
    return m.hexdigest()


def walk():
    for root, dirs, files in os.walk(CLINIC):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for f in files:
            q = Path(root) / f
            yield q, q.relative_to(CLINIC).as_posix()


PY = None


def scripts_using(names):
    """Python files that mention any of the given file or folder names: the scripts that took or analysed that data."""
    global PY
    if PY is None:
        PY = [(q, q.read_text(encoding="utf-8", errors="ignore")) for q, rel in walk()
              if q.suffix == ".py" and "/site/" not in rel and "/.git/" not in rel and not q.name.startswith("_patch")]
    return [q for q, t in PY if any(n in t for n in names)]


def docstring(q):
    try:
        return ast.get_docstring(ast.parse(q.read_text(encoding="utf-8", errors="ignore"))) or ""
    except SyntaxError:
        return ""


def csv_summary(q):
    try:
        with open(q, newline="", encoding="utf-8", errors="ignore") as f:
            r = list(csv.reader(f))
        head, body = (r[0], r[1:]) if r else ([], [])
        ts = [x[0] for x in body if x and re.match(r"\d{4}-\d\d-\d\d", x[0])]
        return head, len(body), (ts[0], ts[-1]) if ts else None
    except Exception as e:
        return [f"(not read: {e})"], 0, None


def write_descriptions(out, folder, key, fs):
    D = DESC.get(key, {})
    stems = {Path(r).stem for r, _ in fs} | {Path(r).parent.name for r, _ in fs}
    used = scripts_using(sorted(n for n in stems if len(n) >= 8 and not n.isdigit()))
    an = out / folder / "analysis"
    for s in used:
        an.mkdir(parents=True, exist_ok=True)
        shutil.copy2(s, an / s.name)
    L = [D.get("title", folder), "=" * 80, "", "Setup (wiring):", "  " + D.get("setup", "Not recorded. Only what the scripts below say is known."), "",
         "Settings for each kind of file in this folder:"]
    L += [f"  {k}: {v}" for k, v in D.get("settings", {"(all)": "Not recorded beyond what the scripts below say."}).items()]
    L += ["", "Notes:", "  " + D.get("notes", "None."), "", f"Files ({len(fs)}; original location under the clinic folder -> this backup):"]
    L += [f"  {r}  ->  {d}" for r, d in fs[:400]] + ([f"  ... and {len(fs) - 400} more, all listed in MAP.csv"] if len(fs) > 400 else [])
    L += ["", "Scripts that mention this data (copied into analysis\\; the full code in its original layout is in code\\):"]
    for s in used:
        L += [f"  {s.relative_to(CLINIC).as_posix()}"] + ["      " + x for x in docstring(s).splitlines()[:25]]
    L += [] if used else ["  none found"]
    (out / folder).mkdir(parents=True, exist_ok=True)
    (out / folder / "TEST_DESCRIPTION.txt").write_text("\n".join(L) + "\n", encoding="utf-8")
    for r, d in fs:
        if d.endswith(".csv"):
            head, n, span = csv_summary(CLINIC / r)
            T = [Path(d).name, "-" * 60, D.get("title", folder), f"Original: {CLINIC / r}", f"Rows: {n}" + (f", from {span[0]} to {span[1]}" if span else ""),
                 "Columns: " + ", ".join(head), ""]
            T += [f"  {c}: {D['columns'][c]}" for c in head if c in D.get("columns", {})]
            T += ["", "Setup, settings and the scripts that took this file: TEST_DESCRIPTION.txt in " + folder]
            t = out / d
            t.with_name(t.stem + "_DESCRIPTION.txt").write_text("\n".join(T) + "\n", encoding="utf-8")


def main(out, dry):
    out = Path(out)
    seen, rows, tests, unplaced = {}, [], {}, []
    homes = plot_homes()
    for q, rel in walk():
        d, key = place(rel, q.suffix.lower())
        d = homes.get(rel, d)
        if d.startswith(("data/unsorted", "notes/general")):
            unplaced.append((rel, d))
        if key:
            tests.setdefault(test_folder(d), (key, []))[1].append((rel, d))
        if dry:
            continue
        h = md5(q) if q.stat().st_size < 2e9 else f"size{q.stat().st_size}"
        if h in seen and seen[h] != d:
            rows.append((rel, seen[h], "byte-identical to the file there; copied once"))
            continue
        seen[h] = d
        t = out / d
        if not t.exists() or t.stat().st_size != q.stat().st_size or t.stat().st_mtime < q.stat().st_mtime - 2:
            t.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(q, t)
        rows.append((rel, d, ""))
    if dry:
        for rel, d in unplaced:
            print("UNPLACED", rel)
        for k, (key, fs) in sorted(tests.items()):
            print(f"{len(fs):6d}  {k}  [{key}]")
        return
    for folder, (key, fs) in tests.items():
        write_descriptions(out, folder, key, fs)
    with open(out / "MAP.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["original path (under C:\\ThatFamily Dropbox\\Sorin Jayaweera\\allSaves\\mudd\\senior\\clinic)", "path on this backup", "note"])
        w.writerows(rows)
    print(f"{len(rows)} files, {len(tests)} test folders, {len(unplaced)} unplaced")


if __name__ == "__main__":
    main(sys.argv[1], "--dry" in sys.argv)
