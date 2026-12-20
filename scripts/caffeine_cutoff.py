#!/usr/bin/env python3
"""Zero-dependency CLI for caffeine half-life decay and bedtime cutoff planning.

Uses the first-order pharmacokinetic decay model C(t) = C0 * 0.5^(t / t_half)
with EFSA (2015) healthy-adult half-life benchmarks (2h fast, 4h typical, 8h slow)
and optional Knutti et al. (1982) late-pregnancy reference (10.5h).

License: CC-BY-4.0
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

DATA_JSON = Path(__file__).resolve().parent.parent / "data" / "caffeine-drinks.json"


def load_drinks() -> list[dict]:
    payload = json.loads(DATA_JSON.read_text(encoding="utf-8"))
    return payload["drinks"]


def parse_hhmm(value: str) -> int:
    parts = value.strip().split(":")
    if len(parts) != 2 or not all(p.isdigit() for p in parts):
        raise ValueError(f"Expected 24-hour HH:MM format, got: {value!r}")
    hh, mm = int(parts[0]), int(parts[1])
    if not (0 <= hh <= 23 and 0 <= mm <= 59):
        raise ValueError(f"Time out of range: {value!r}")
    return hh * 60 + mm


def format_clock(minutes_from_midnight: int) -> str:
    day_shift = ""
    mins = minutes_from_midnight
    if mins < 0:
        mins += 1440
        day_shift = " (previous day)"
    elif mins >= 1440:
        mins -= 1440
        day_shift = " (next day)"
    hh = (mins // 60) % 24
    mm = mins % 60
    ampm = "AM" if hh < 12 else "PM"
    hh12 = hh % 12 or 12
    return f"{hh12}:{mm:02d} {ampm} ({hh:02d}:{mm:02d}){day_shift}"


def cutoff_hours(initial_mg: float, ceiling_mg: float, half_life_h: float) -> float:
    if initial_mg <= ceiling_mg or initial_mg <= 0:
        return 0.0
    return half_life_h * math.log2(initial_mg / ceiling_mg)


def remaining_mg(initial_mg: float, elapsed_hours: float, half_life_h: float) -> float:
    if initial_mg <= 0:
        return 0.0
    return initial_mg * (0.5 ** (elapsed_hours / half_life_h))


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Calculate caffeine remaining at bedtime and latest cutoff times (EFSA 2h/4h/8h half-lives)."
    )
    parser.add_argument("--list", action="store_true", help="List all verified drinks and exit.")
    parser.add_argument("--drink", type=str, help="Drink slug from data/caffeine-drinks.json (e.g. matcha-2g, drip-coffee-usda).")
    parser.add_argument("--mg", type=float, help="Custom caffeine dose in mg (overrides --drink).")
    parser.add_argument("--servings", type=float, default=1.0, help="Number of servings (default: 1.0).")
    parser.add_argument("--bedtime", type=str, default="23:00", help="Target bedtime in 24-hour HH:MM (default: 23:00).")
    parser.add_argument("--ceiling", type=float, default=25.0, help="Target max caffeine at bedtime in mg (default: 25).")
    parser.add_argument("--drink-time", type=str, help="Optional consumption time in 24-hour HH:MM to compute mg remaining at bedtime.")
    parser.add_argument("--half-life", type=float, help="Optional single custom half-life in hours instead of EFSA 2h/4h/8h table.")
    parser.add_argument("--include-pregnancy-ref", action="store_true", help="Include Knutti et al. (1982) 10.5h late-pregnancy reference.")
    parser.add_argument("--json", action="store_true", help="Output JSON instead of formatted text.")
    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    drinks = load_drinks()

    if args.list:
        if args.json:
            print(json.dumps(drinks, indent=2, ensure_ascii=False))
        else:
            print(f"{'SLUG':<28} {'MG':>6}  {'SERVING':<26} {'SOURCE'}")
            print("-" * 82)
            for d in drinks:
                print(f"{d['slug']:<28} {d['caffeine_mg']:>6.1f}  {d['serving_label']:<26} {d['source_short']}")
        return 0

    if args.mg is not None:
        if args.mg < 0:
            parser.error("--mg must be non-negative")
        label = f"Custom dose ({args.mg:.1f} mg)"
        dose_mg = args.mg * args.servings
        source = "User input"
    elif args.drink:
        match = next((d for d in drinks if d["slug"] == args.drink), None)
        if not match:
            print(f"Error: unknown drink slug {args.drink!r}. Run with --list to see valid slugs.", file=sys.stderr)
            return 1
        label = f"{match['name']} ({match['serving_label']})"
        dose_mg = float(match["caffeine_mg"]) * args.servings
        source = match["source_short"]
    else:
        parser.error("Provide --drink <slug>, --mg <amount>, or --list")
        return 2

    if args.ceiling <= 0:
        parser.error("--ceiling must be positive")
    if args.servings <= 0:
        parser.error("--servings must be positive")

    bed_mins = parse_hhmm(args.bedtime)

    if args.half_life is not None:
        if args.half_life <= 0:
            parser.error("--half-life must be positive")
        profiles = [("custom", args.half_life)]
    else:
        profiles = [("fast_2h", 2.0), ("typical_4h", 4.0), ("slow_8h", 8.0)]
        if args.include_pregnancy_ref:
            profiles.append(("pregnancy_ref_10_5h", 10.5))

    elapsed_h = None
    if args.drink_time:
        drink_mins = parse_hhmm(args.drink_time)
        diff_mins = bed_mins - drink_mins
        if diff_mins < 0:
            diff_mins += 1440
        elapsed_h = diff_mins / 60.0

    results = []
    for profile_name, hl in profiles:
        hrs = cutoff_hours(dose_mg, args.ceiling, hl)
        if hrs == 0.0:
            latest_str = "Anytime (already <= ceiling)"
        elif hrs > 24.0:
            latest_str = ">24h prior (day before)"
        else:
            latest_str = format_clock(round(bed_mins - hrs * 60))

        entry = {
            "profile": profile_name,
            "half_life_hours": hl,
            "cutoff_hours_before_bed": round(hrs, 2),
            "latest_consumption_time": latest_str,
        }
        if elapsed_h is not None:
            rem = remaining_mg(dose_mg, elapsed_h, hl)
            entry["elapsed_hours_to_bed"] = round(elapsed_h, 2)
            entry["remaining_at_bedtime_mg"] = round(rem, 2)
            entry["pct_remaining_at_bedtime"] = round((rem / dose_mg) * 100.0, 1) if dose_mg > 0 else 0.0
        results.append(entry)

    payload = {
        "drink": label,
        "servings": args.servings,
        "initial_caffeine_mg": round(dose_mg, 2),
        "source": source,
        "bedtime": args.bedtime,
        "bedtime_ceiling_mg": args.ceiling,
        "profiles": results,
    }

    if args.json:
        print(json.dumps(payload, indent=2, ensure_ascii=False))
        return 0

    print(f"Drink:    {label} x {args.servings:g} = {dose_mg:.1f} mg ({source})")
    print(f"Bedtime:  {format_clock(bed_mins)} | Target ceiling: <= {args.ceiling:g} mg")
    print()
    if elapsed_h is not None:
        print(f"If consumed at {args.drink_time} ({elapsed_h:.2f} h before bedtime):")
        print(f"{'PROFILE':<22} {'HALF-LIFE':>9}  {'LEFT AT BED':>12}  {'CUTOFF GAP':>11}  {'LATEST TIME'}")
        print("-" * 86)
        for r in results:
            print(
                f"{r['profile']:<22} {r['half_life_hours']:>7.1f} h  "
                f"{r['remaining_at_bedtime_mg']:>9.1f} mg  "
                f"{r['cutoff_hours_before_bed']:>9.2f} h  "
                f"{r['latest_consumption_time']}"
            )
    else:
        print(f"{'PROFILE':<22} {'HALF-LIFE':>9}  {'CUTOFF GAP':>11}  {'LATEST TIME'}")
        print("-" * 72)
        for r in results:
            print(
                f"{r['profile']:<22} {r['half_life_hours']:>7.1f} h  "
                f"{r['cutoff_hours_before_bed']:>9.2f} h  "
                f"{r['latest_consumption_time']}"
            )
    print("\nModel note: First-order exponential decay assuming immediate absorption; individual clearance varies.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
