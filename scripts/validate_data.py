#!/usr/bin/env python3
"""Zero-dependency validator for carrabre/caffeine-half-life-and-sleep-data."""

from __future__ import annotations

import csv
import json
import math
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"

FORBIDDEN_DATA_TOKENS = {"nan", "undefined", "null", "infinity", "-infinity"}
FORBIDDEN_README_SUBSTRINGS = [
    "/caffeine-half-life-calculator",
    "/daily-japan-tea-map-quiz",
]

KEY_MATRIX_DRINKS = [
    ("cold_brew_205mg", 205.0),
    ("drip_coffee_maff_144mg", 144.0),
    ("espresso_double_127mg", 127.0),
    ("drip_coffee_usda_95mg", 95.0),
    ("gyokuro_60ml_96mg", 96.0),
    ("black_tea_240ml_72mg", 72.0),
    ("matcha_2g_64mg", 64.0),
    ("matcha_1_5g_48mg", 48.0),
    ("sencha_200ml_40mg", 40.0),
    ("hojicha_200ml_40mg", 40.0),
    ("genmaicha_200ml_20mg", 20.0),
]


def fail(msg: str) -> None:
    print(f"FAIL: {msg}", file=sys.stderr)
    raise SystemExit(1)


def check_no_forbidden_tokens(path: Path) -> None:
    if path.suffix == ".csv":
        with path.open(encoding="utf-8", newline="") as f:
            for row_idx, row in enumerate(csv.reader(f), start=1):
                for col_idx, cell in enumerate(row, start=1):
                    val = cell.strip()
                    if not val:
                        fail(f"{path.name} row {row_idx} col {col_idx} is empty")
                    if val.lower() in FORBIDDEN_DATA_TOKENS:
                        fail(f"{path.name} row {row_idx} col {col_idx} has forbidden token {cell!r}")
    elif path.suffix == ".json":
        text = path.read_text(encoding="utf-8")
        data = json.loads(text)

        def walk(obj, loc="root"):
            if obj is None:
                fail(f"{path.name} has JSON null at {loc}")
            if isinstance(obj, float) and (math.isnan(obj) or math.isinf(obj)):
                fail(f"{path.name} has non-finite float at {loc}")
            if isinstance(obj, str) and obj.strip().lower() in FORBIDDEN_DATA_TOKENS:
                fail(f"{path.name} has forbidden token {obj!r} at {loc}")
            if isinstance(obj, dict):
                for k, v in obj.items():
                    walk(v, f"{loc}.{k}")
            elif isinstance(obj, list):
                for i, v in enumerate(obj):
                    walk(v, f"{loc}[{i}]")

        walk(data)


def main() -> None:
    required = [
        ROOT / "LICENSE",
        ROOT / "NOTICE",
        ROOT / ".zenodo.json",
        ROOT / "README.md",
        DATA_DIR / "caffeine-drinks.csv",
        DATA_DIR / "caffeine-drinks.json",
        DATA_DIR / "efsa-half-life-decay-matrix.csv",
        DATA_DIR / "bedtime-cutoff-schedule.csv",
        ROOT / "scripts" / "caffeine_cutoff.py",
    ]
    for p in required:
        if not p.is_file():
            fail(f"Missing required file: {p.relative_to(ROOT)}")

    # Check canonical CC-BY-4.0 LICENSE
    lic_text = (ROOT / "LICENSE").read_text(encoding="utf-8")
    if "Attribution 4.0 International" not in lic_text or "Creative Commons Corporation" not in lic_text:
        fail("LICENSE does not contain canonical CC-BY-4.0 text")

    # Check .zenodo.json
    zenodo = json.loads((ROOT / ".zenodo.json").read_text(encoding="utf-8"))
    if zenodo.get("version") != "1.0.0":
        fail(f".zenodo.json version must be 1.0.0, got {zenodo.get('version')!r}")
    if zenodo.get("license") != "cc-by-4.0":
        fail(f".zenodo.json license must be cc-by-4.0, got {zenodo.get('license')!r}")

    # Check README for forbidden undeployed paths
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    for bad in FORBIDDEN_README_SUBSTRINGS:
        if bad in readme:
            fail(f"README.md contains forbidden undeployed route reference: {bad}")

    # Validate zero forbidden tokens across all data files
    for p in [
        DATA_DIR / "caffeine-drinks.csv",
        DATA_DIR / "caffeine-drinks.json",
        DATA_DIR / "efsa-half-life-decay-matrix.csv",
        DATA_DIR / "bedtime-cutoff-schedule.csv",
    ]:
        check_no_forbidden_tokens(p)

    # 1:1 parity between caffeine-drinks.csv and caffeine-drinks.json
    with (DATA_DIR / "caffeine-drinks.csv").open(encoding="utf-8", newline="") as f:
        csv_drinks = list(csv.DictReader(f))
    json_payload = json.loads((DATA_DIR / "caffeine-drinks.json").read_text(encoding="utf-8"))
    json_drinks = json_payload["drinks"]

    if len(csv_drinks) != len(json_drinks) or len(csv_drinks) != json_payload["drink_count"]:
        fail("Drink count mismatch between CSV and JSON")

    slugs = set()
    for c_row, j_row in zip(csv_drinks, json_drinks):
        if c_row["slug"] in slugs:
            fail(f"Duplicate drink slug: {c_row['slug']}")
        slugs.add(c_row["slug"])
        for key in ["slug", "name", "category", "serving_unit", "serving_label", "source_short", "source_url"]:
            if c_row[key] != j_row[key]:
                fail(f"Parity mismatch on {c_row['slug']}.{key}: {c_row[key]!r} != {j_row[key]!r}")
        if abs(float(c_row["caffeine_mg"]) - float(j_row["caffeine_mg"])) > 1e-6:
            fail(f"Caffeine mg mismatch on {c_row['slug']}")

    # Verify decay matrix arithmetic + published matcha-before-bed checkpoints
    with (DATA_DIR / "efsa-half-life-decay-matrix.csv").open(encoding="utf-8", newline="") as f:
        decay_rows = list(csv.DictReader(f))

    if len(decay_rows) == 0:
        fail("Decay matrix is empty")

    checkpoints = {}
    for row in decay_rows:
        t = float(row["hours_elapsed"])
        hl = float(row["half_life_hours"])
        expected_frac = 0.5 ** (t / hl)
        got_pct = float(row["pct_remaining"])
        if abs(got_pct - expected_frac * 100.0) > 0.011:
            fail(f"Decay pct mismatch at t={t}, hl={hl}: got {got_pct}, expected {expected_frac * 100:.2f}")
        for col, init_mg in KEY_MATRIX_DRINKS:
            got_mg = float(row[f"{col}_rem_mg"])
            exp_mg = init_mg * expected_frac
            if abs(got_mg - exp_mg) > 0.011:
                fail(f"Decay mg mismatch for {col} at t={t}, hl={hl}: got {got_mg}, expected {exp_mg:.2f}")
        checkpoints[(t, row["half_life_profile"])] = float(row["matcha_2g_64mg_rem_mg"])

    # Exact verification against repo matcha-before-bed.ts (2g = 64 mg)
    expected_matcha_2g = {
        (3.0, "fast_2h"): 23,
        (3.0, "typical_4h"): 38,
        (3.0, "slow_8h"): 49,
        (5.0, "fast_2h"): 11,
        (5.0, "typical_4h"): 27,
        (5.0, "slow_8h"): 41,
        (7.0, "fast_2h"): 6,
        (7.0, "typical_4h"): 19,
        (7.0, "slow_8h"): 35,
    }
    for (t, profile), exp_round in expected_matcha_2g.items():
        if (t, profile) not in checkpoints:
            fail(f"Missing matcha checkpoint {(t, profile)}")
        hl_map = {"fast_2h": 2.0, "typical_4h": 4.0, "slow_8h": 8.0}
        exact_val = 64.0 * (0.5 ** (t / hl_map[profile]))
        if round(exact_val) != exp_round:
            fail(f"Matcha 2g exact checkpoint {(t, profile)} mismatch: round({exact_val}) != {exp_round}")
        if abs(checkpoints[(t, profile)] - exact_val) > 0.011:
            fail(f"Matcha 2g CSV checkpoint {(t, profile)} drift: {checkpoints[(t, profile)]} vs {exact_val:.4f}")

    # Verify bedtime cutoff schedule arithmetic
    with (DATA_DIR / "bedtime-cutoff-schedule.csv").open(encoding="utf-8", newline="") as f:
        cutoff_rows = list(csv.DictReader(f))

    expected_cutoff_rows = len(csv_drinks) * 4
    if len(cutoff_rows) != expected_cutoff_rows:
        fail(f"Expected {expected_cutoff_rows} cutoff rows, got {len(cutoff_rows)}")

    for row in cutoff_rows:
        mg = float(row["initial_caffeine_mg"])
        ceil = float(row["bedtime_ceiling_mg"])
        for col, hl in [
            ("cutoff_hours_fast_2h", 2.0),
            ("cutoff_hours_typical_4h", 4.0),
            ("cutoff_hours_slow_8h", 8.0),
            ("cutoff_hours_pregnancy_ref_10_5h", 10.5),
        ]:
            exp = 0.0 if mg <= ceil or mg <= 0 else hl * math.log2(mg / ceil)
            got = float(row[col])
            if abs(got - exp) > 0.011:
                fail(f"Cutoff mismatch for {row['drink_slug']} ceil={ceil} {col}: got {got}, expected {exp:.2f}")

    # Smoke-test CLI
    cli_proc = subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "caffeine_cutoff.py"), "--drink", "matcha-2g", "--bedtime", "23:00", "--ceiling", "25", "--drink-time", "16:00", "--json"],
        capture_output=True,
        text=True,
        check=False,
    )
    if cli_proc.returncode != 0:
        fail(f"CLI exited with {cli_proc.returncode}: {cli_proc.stderr}")
    cli_data = json.loads(cli_proc.stdout)
    if cli_data["initial_caffeine_mg"] != 64.0:
        fail("CLI smoke test returned unexpected initial_caffeine_mg")

    print(
        f"PASS: Validated {len(csv_drinks)} drinks (CSV+JSON 1:1 parity), "
        f"{len(decay_rows)} decay matrix rows, {len(cutoff_rows)} bedtime cutoff rows, "
        f"all 9 matcha-before-bed checkpoints, LICENSE, .zenodo.json, README guardrails, and CLI."
    )


if __name__ == "__main__":
    main()
