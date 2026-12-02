#!/usr/bin/env python3
"""
CompBond Open Data — Reproducible 2026 Econometric & Actuarial Summary Script
==============================================================================

Computes every published descriptive statistic directly from `data/*.csv` using
Python's standard library (zero external dependencies) so researchers and reviewers
can independently audit every aggregate cited in README.md and CompBond reports.
"""

from __future__ import annotations

import csv
import statistics
from collections import Counter, defaultdict
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data"


def load_csv(name: str) -> list[dict[str, str]]:
    with (DATA_DIR / name).open("r", encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def main() -> None:
    cc = load_csv("class-codes-2026.csv")
    wc = load_csv("state-wc-2026.csv")
    bonds = load_csv("state-bonds-2026.csv")
    settle = load_csv("state-settlement-2026.csv")
    fed = load_csv("federal-and-intl-statutes-2026.csv")

    print("=== COMPBOND OPEN DATA (v2026.12.1) — REPRODUCIBLE BENCHMARKS ===\n")

    # 1. Class codes summary
    mids = [float(r["benchmark_mid_per_100"]) for r in cc]
    low_cc = min(cc, key=lambda r: float(r["benchmark_mid_per_100"]))
    high_cc = max(cc, key=lambda r: float(r["benchmark_mid_per_100"]))
    tiers = Counter(r["risk_tier"] for r in cc)
    print(f"[1] Workers' Comp Class Codes (n={len(cc)})")
    print(f"    Median midpoint rate / $100 payroll : ${statistics.median(mids):.2f}")
    print(f"    Mean midpoint rate / $100 payroll   : ${statistics.mean(mids):.2f}")
    print(f"    Lowest code                         : {low_cc['code']} ({low_cc['short_title']}) @ ${float(low_cc['benchmark_mid_per_100']):.2f}")
    print(f"    Highest code                        : {high_cc['code']} ({high_cc['short_title']}) @ ${float(high_cc['benchmark_mid_per_100']):.2f}")
    print(f"    Risk tiers                          : {dict(tiers)}\n")

    # 2. State WC bureaus & rate indices
    mults = [float(r["rate_multiplier"]) for r in wc]
    min_wc = min(wc, key=lambda r: float(r["rate_multiplier"]))
    max_wc = max(wc, key=lambda r: float(r["rate_multiplier"]))
    bureaus = Counter(r["bureau_type"] for r in wc)
    ghosts = Counter(r["ghost_policy_status"] for r in wc)
    print(f"[2] 50-State Workers' Comp Bureaus & Cost Index (n={len(wc)})")
    print(f"    Bureau split                        : {dict(bureaus)}")
    print(f"    Ghost policy status                 : {dict(ghosts)}")
    print(f"    Cost index min / median / max       : {float(min_wc['rate_multiplier']):.2f}x ({min_wc['state_code']}) / {statistics.median(mults):.2f}x / {float(max_wc['rate_multiplier']):.2f}x ({max_wc['state_code']})")
    print(f"    Max/Min spread                      : {float(max_wc['rate_multiplier']) / float(min_wc['rate_multiplier']):.2f}x")
    by_region_wc: dict[str, list[float]] = defaultdict(list)
    for r in wc:
        by_region_wc[r["census_region"]].append(float(r["rate_multiplier"]))
    print("    Mean cost index by Census Region    :", {k: round(statistics.mean(v), 3) for k, v in sorted(by_region_wc.items())})
    print()

    # 3. State Surety Bonds
    dealer_vals = [int(r["dealer_bond_baseline_usd"]) for r in bonds]
    contractor_vals = [int(r["contractor_bond_baseline_usd"]) for r in bonds]
    scopes = Counter(r["contractor_scope"] for r in bonds)
    title_mults = Counter(r["bonded_title_multiplier"] for r in bonds)
    max_dealer = [r["state_code"] for r in bonds if int(r["dealer_bond_baseline_usd"]) == max(dealer_vals)]
    min_dealer = [r["state_code"] for r in bonds if int(r["dealer_bond_baseline_usd"]) == min(dealer_vals)]
    print(f"[3] 50-State Surety Bond Statutory Limits (n={len(bonds)})")
    print(f"    Contractor scope                    : {dict(scopes)}")
    print(f"    Contractor baseline min/med/max     : ${min(contractor_vals):,} / ${int(statistics.median(contractor_vals)):,} / ${max(contractor_vals):,}")
    print(f"    Dealer baseline min/med/max         : ${min(dealer_vals):,} ({','.join(min_dealer)}) / ${int(statistics.median(dealer_vals)):,} / ${max(dealer_vals):,} ({','.join(max_dealer)})")
    print(f"    Bonded title multipliers            : {dict(title_mults)}\n")

    # 4. State Statutory TTD / PPD Caps
    ttds = [int(r["max_weekly_ttd_usd"]) for r in settle]
    ppds = [int(r["max_weekly_ppd_usd"]) for r in settle]
    top5_ttd = sorted(settle, key=lambda r: int(r["max_weekly_ttd_usd"]), reverse=True)[:5]
    bot5_ttd = sorted(settle, key=lambda r: int(r["max_weekly_ttd_usd"]))[:5]
    top_arm = max(settle, key=lambda r: int(r["arm_weeks"]))
    by_region_ttd: dict[str, list[int]] = defaultdict(list)
    for r in settle:
        by_region_ttd[r["census_region"]].append(int(r["max_weekly_ttd_usd"]))
    print(f"[4] 50-State Statutory Injury Benefit Caps (n={len(settle)})")
    print(f"    Max Weekly TTD min / med / mean / max : ${min(ttds):,} / ${statistics.median(ttds):,.1f} / ${statistics.mean(ttds):,.1f} / ${max(ttds):,}")
    print(f"    Max Weekly TTD spread (Max / Min)     : {max(ttds) / min(ttds):.2f}x")
    print(f"    Max Weekly PPD min / med / mean / max : ${min(ppds):,} / ${statistics.median(ppds):,.1f} / ${statistics.mean(ppds):,.1f} / ${max(ppds):,}")
    print("    Top 5 TTD states                      :", ", ".join(f"{r['state_code']} ${int(r['max_weekly_ttd_usd']):,}" for r in top5_ttd))
    print("    Bottom 5 TTD states                   :", ", ".join(f"{r['state_code']} ${int(r['max_weekly_ttd_usd']):,}" for r in bot5_ttd))
    print(f"    Longest scheduled arm weeks           : {top_arm['state_code']} ({top_arm['arm_weeks']} wks)")
    print("    Mean TTD cap by Census Region         :", {k: f"${round(statistics.mean(v)):,}" for k, v in sorted(by_region_ttd.items())})
    print()

    # 5. Federal & UK Statutes
    print(f"[5] Federal & International Statutory Thresholds (n={len(fed)})")
    for r in fed:
        ceil = f"{r['currency']} {int(r['statutory_ceiling_amount']):,}" if r["statutory_ceiling_amount"] else "Uncapped"
        print(f"    - {r['statute_id']}: {r['primary_citation']} | Floor {r['currency']} {int(r['statutory_floor_amount']):,} | Ceiling {ceil}")


if __name__ == "__main__":
    main()
