#!/usr/bin/env python3
"""
CompBond Open Data (v2026.12.2) — Reproducible Econometric & Actuarial Verification Script
==========================================================================================

Computes every published descriptive statistic, external-validity correlation
(Pearson r & Spearman rho against Oregon DCBS CY 2024), longitudinal wage growth
(2019–2025 BLS QCEW panel), and industry injury profile (2025 BLS SOII) directly
from `data/*.csv` using Python's standard library (zero external dependencies).
"""

from __future__ import annotations

import csv
import math
import statistics
from collections import Counter, defaultdict
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data"


def load_csv(name: str) -> list[dict[str, str]]:
    with (DATA_DIR / name).open("r", encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def pearson_r(xs: list[float], ys: list[float]) -> float:
    mx, my = statistics.mean(xs), statistics.mean(ys)
    num = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    den = math.sqrt(sum((x - mx) ** 2 for x in xs) * sum((y - my) ** 2 for y in ys))
    return num / den


def spearman_rho(xs: list[float], ys: list[float]) -> float:
    def rank_vec(vals: list[float]) -> list[float]:
        # Standard average-rank (midrank) assignment for ties, matching R cor(..., method="spearman") & SciPy.
        order = sorted(range(len(vals)), key=lambda i: vals[i])
        out = [0.0] * len(vals)
        pos = 0
        while pos < len(order):
            end = pos
            while end + 1 < len(order) and vals[order[end + 1]] == vals[order[pos]]:
                end += 1
            avg_rank = (pos + end) / 2.0 + 1.0
            for k in range(pos, end + 1):
                out[order[k]] = avg_rank
            pos = end + 1
        return out

    return pearson_r(rank_vec(xs), rank_vec(ys))


def main() -> None:
    cc = load_csv("class-codes-2026.csv")
    wc = load_csv("state-wc-2026.csv")
    bonds = load_csv("state-bonds-2026.csv")
    settle = load_csv("state-settlement-2026.csv")
    fed = load_csv("federal-and-intl-statutes-2026.csv")
    saww = load_csv("bls-saww-2026.csv")
    panel = load_csv("panel-bls-qcew-2019-2026.csv")
    oregon = load_csv("oregon-dcbs-wc-rate-ranking-2024.csv")
    soii = load_csv("bls-soii-injury-rates-2021-2025.csv")
    comp = load_csv("compliance-enforcement-2026.csv")

    print("=== COMPBOND OPEN DATA (v2026.12.4) — REPRODUCIBLE ACADEMIC SUMMARY ===\n")

    # 1. Class codes
    mids = [float(r["benchmark_mid_per_100"]) for r in cc]
    print(f"[1] Core Class Codes (n={len(cc)}) | Median=${statistics.median(mids):.2f} | Mean=${statistics.mean(mids):.2f}")

    # 2. State WC + External Validity vs Oregon DCBS CY 2024
    xs = [float(r["rate_multiplier"]) for r in wc]
    ys = [float(r["oregon_dcbs_2024_index_usd"]) for r in wc]
    r_val = pearson_r(xs, ys)
    rho_val = spearman_rho(xs, ys)
    print(f"[2] 50-State WC Bureaus & External Validity (n={len(wc)})")
    print(f"    Bureau split                        : {dict(Counter(r['bureau_type'] for r in wc))}")
    print(f"    External validity vs Oregon DCBS 24 : Pearson r = {r_val:.4f} | Spearman rho = {rho_val:.4f}")
    print(f"    Oregon DCBS 51-jur range (incl. DC) : ${float(oregon[-1]['index_rate_per_100_payroll_usd']):.2f} ({oregon[-1]['state_code']}) to ${float(oregon[0]['index_rate_per_100_payroll_usd']):.2f} ({oregon[0]['state_code']}), median $1.09\n")

    # 3. Bonds (with parsed notary stats)
    notary_req = [int(r["notary_bond_usd"]) for r in bonds if r["notary_bond_required"] == "true"]
    print(f"[3] 50-State Surety Bonds (n={len(bonds)})")
    print(f"    Notary bond mandatory in            : {len(notary_req)} / 50 states (median ${int(statistics.median(notary_req)):,}, max ${max(notary_req):,})")
    print(f"    Tiered contractor bond regimes      : {sum(1 for r in bonds if r['contractor_is_tiered'] == 'true')} / 50 states\n")

    # 4. Settlement exact caps & BLS TTD adequacy ratio
    ttds = [float(r["max_weekly_ttd_exact_usd"]) for r in settle]
    ratios = [float(r["ttd_cap_to_bls_saww_pct"]) for r in saww]
    min_r = min(saww, key=lambda r: float(r["ttd_cap_to_bls_saww_pct"]))
    max_r = max(saww, key=lambda r: float(r["ttd_cap_to_bls_saww_pct"]))
    print(f"[4] 50-State Statutory TTD/PPD Caps & BLS SAWW Adequacy (n={len(settle)})")
    print(f"    Exact TTD min / median / max        : ${min(ttds):,.2f} / ${statistics.median(ttds):,.2f} / ${max(ttds):,.2f} ({max(ttds)/min(ttds):.2f}x spread)")
    print(f"    Monthly-converted statutory states  : {[r['state_code'] for r in settle if r['is_monthly_converted'] == 'true']}")
    print(f"    Spendable/after-tax wage states     : {[r['state_code'] for r in settle if r['wage_base_type'] == 'spendable_after_tax']}")
    print(f"    TTD Cap / BLS SAWW median           : {statistics.median(ratios):.1f}% (min {min_r['state_code']} {min_r['ttd_cap_to_bls_saww_pct']}%, max {max_r['state_code']} {max_r['ttd_cap_to_bls_saww_pct']}%)\n")

    # 5. Longitudinal 2019–2026 BLS QCEW Panel (408 rows)
    by_yr: dict[str, list[int]] = defaultdict(list)
    by_yr_con: dict[str, list[float]] = defaultdict(list)
    suppressed_total = 0
    for r in panel:
        by_yr[r["period_label"]].append(int(r["total_covered_avg_weekly_wage_usd"]))
        if r["construction_disclosure_suppressed"] == "true":
            suppressed_total += 1
        elif r["construction_payroll_share_pct"] != "":
            by_yr_con[r["period_label"]].append(float(r["construction_payroll_share_pct"]))
    p2019 = statistics.mean(by_yr["2019"])
    p2025 = statistics.mean(by_yr["2025"])
    cagr = ((p2025 / p2019) ** (1 / 6) - 1) * 100
    print(f"[5] 2019–2026 51-Jurisdiction BLS QCEW Panel (n={len(panel)} rows = 51 x 8 periods)")
    print(f"    Mean SAWW 2019 -> 2025 (6-yr CAGR)  : ${p2019:,.1f} -> ${p2025:,.1f} (+{((p2025/p2019)-1)*100:.1f}% cumulative, {cagr:.2f}%/yr CAGR)")
    print(f"    Mean SAWW 2026 Q1 (51 jurisdictions): ${statistics.mean(by_yr['2026 Q1']):,.1f}")
    print(f"    Mean Construction Payroll Share 2024: {statistics.mean(by_yr_con['2024']):.2f}% (disclosed n={len(by_yr_con['2024'])}/51)")
    print(f"    Mean Construction Payroll Share 2025: {statistics.mean(by_yr_con['2025']):.2f}% (disclosed n={len(by_yr_con['2025'])}/51; {suppressed_total} total CIPSEA-suppressed cells coded null)\n")

    # 6. Official BLS SOII 2025 Injury Rates
    s2025 = sorted([r for r in soii if r["year"] == "2025"], key=lambda r: float(r["trc_rate_per_100_fte"]), reverse=True)
    print(f"[6] Official BLS SOII Injury Incidence Panel 2021–2025 (n={len(soii)} rows = 16 NAICS x 5 yrs)")
    print("    Top 5 TRC rates (2025 / 100 FTE)    :", ", ".join(f"{r['naics_code']} {r['trc_rate_per_100_fte']}" for r in s2025[:5]))
    print("    Lowest 3 TRC rates (2025 / 100 FTE) :", ", ".join(f"{r['naics_code']} {r['trc_rate_per_100_fte']}" for r in s2025[-3:]))
    print(f"\n[7] Federal & UK Statutes (n={len(fed)}) + 2026 Compliance Enforcement Rules (n={len(comp)})")
    print(f"    Total corpus: {len(cc)+len(wc)+len(bonds)+len(settle)+len(fed)+len(saww)+len(panel)+len(oregon)+len(soii)+len(comp)} records across 10 tables.")


if __name__ == "__main__":
    main()
