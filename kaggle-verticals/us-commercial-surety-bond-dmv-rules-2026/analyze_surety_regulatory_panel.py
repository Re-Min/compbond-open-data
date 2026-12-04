#!/usr/bin/env python3
"""
CompBond Academic Vertical Package #3 — Zero-Dependency QA Auditor & Empirical Analyzer
=======================================================================================
Verifies First Normal Form (1NF) schema compliance, 50-state FIPS referential parity,
exact numeric/underwriting accounting invariants, Wave 4B federal statutory hygiene,
scholarly prose hygiene, and SHA-256 cryptographic integrity across all four CSV tables:

  1. state-contractor-license-bonds-2026.csv     (50 rows x 31 cols)
  2. state-auto-dealer-bonds-dmv-2026.csv        (50 rows x 28 cols)
  3. state-dmv-bonded-title-rules-2026.csv       (50 rows x 27 cols)
  4. federal-commercial-surety-statutes-2026.csv (18 rows x 20 cols)

Also reproduces all cross-state regulatory dispersion, regional Kruskal-Wallis tests,
contractor vs. auto dealer penal sum ratios, DMV bonded-title regime statistics, and
federal commercial surety enforcement clock summaries with zero external dependencies.

Usage:
  python3 analyze_surety_regulatory_panel.py
  python3 analyze_surety_regulatory_panel.py --json
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

PKG_DIR = Path(__file__).resolve().parent

EXPECTED_TABLES = {
    "state-contractor-license-bonds-2026.csv": (50, 31),
    "state-auto-dealer-bonds-dmv-2026.csv": (50, 28),
    "state-dmv-bonded-title-rules-2026.csv": (50, 27),
    "federal-commercial-surety-statutes-2026.csv": (18, 20),
}

EXPECTED_50_FIPS = {
    "AL": "01", "AK": "02", "AZ": "04", "AR": "05", "CA": "06",
    "CO": "08", "CT": "09", "DE": "10", "FL": "12", "GA": "13",
    "HI": "15", "ID": "16", "IL": "17", "IN": "18", "IA": "19",
    "KS": "20", "KY": "21", "LA": "22", "ME": "23", "MD": "24",
    "MA": "25", "MI": "26", "MN": "27", "MS": "28", "MO": "29",
    "MT": "30", "NE": "31", "NV": "32", "NH": "33", "NJ": "34",
    "NM": "35", "NY": "36", "NC": "37", "ND": "38", "OH": "39",
    "OK": "40", "OR": "41", "PA": "42", "RI": "44", "SC": "45",
    "SD": "46", "TN": "47", "TX": "48", "UT": "49", "VT": "50",
    "VA": "51", "WA": "53", "WV": "54", "WI": "55", "WY": "56",
}


def load_csv(fname: str) -> tuple[list[str], list[dict[str, str]]]:
    with (PKG_DIR / fname).open("r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        return list(reader.fieldnames or []), list(reader)


def parse_opt_int(val: str) -> int | None:
    return None if val == "" else int(val)


def parse_opt_float(val: str) -> float | None:
    return None if val == "" else float(val)


def parse_bool(val: str) -> bool:
    if val == "true":
        return True
    if val == "false":
        return False
    raise ValueError(f"Expected 'true'/'false', got {val!r}")


def percentile(sorted_vals: list[float], p: float) -> float:
    n = len(sorted_vals)
    idx = (n - 1) * (p / 100.0)
    lo = math.floor(idx)
    hi = math.ceil(idx)
    if lo == hi:
        return float(sorted_vals[lo])
    return float(sorted_vals[lo] + (sorted_vals[hi] - sorted_vals[lo]) * (idx - lo))


def midranks(vals: list[float]) -> list[float]:
    n = len(vals)
    order = sorted(range(n), key=lambda i: vals[i])
    ranks = [0.0] * n
    i = 0
    while i < n:
        j = i
        while j + 1 < n and vals[order[j + 1]] == vals[order[i]]:
            j += 1
        avg_rank = 0.5 * (i + j) + 1.0
        for k in range(i, j + 1):
            ranks[order[k]] = avg_rank
        i = j + 1
    return ranks


def pearson_r(xs: list[float], ys: list[float]) -> float:
    n = len(xs)
    mx = sum(xs) / n
    my = sum(ys) / n
    num = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    dx = sum((x - mx) ** 2 for x in xs)
    dy = sum((y - my) ** 2 for y in ys)
    return num / math.sqrt(dx * dy)


def spearman_rho(xs: list[float], ys: list[float]) -> float:
    return pearson_r(midranks(xs), midranks(ys))


def kruskal_wallis_h(groups: list[list[float]]) -> dict[str, float]:
    """Kruskal-Wallis H statistic with tie correction and chi-square tail approximation."""
    flat: list[tuple[float, int]] = []
    for g_idx, g in enumerate(groups):
        for v in g:
            flat.append((float(v), g_idx))
    n = len(flat)
    ranks = midranks([v for v, _ in flat])

    # Tie correction factor
    counts = Counter(v for v, _ in flat)
    tie_sum = sum(t ** 3 - t for t in counts.values() if t > 1)
    tie_corr = 1.0 - tie_sum / (n ** 3 - n) if n > 1 else 1.0

    rank_sums = [0.0] * len(groups)
    for r, (_, g_idx) in zip(ranks, flat):
        rank_sums[g_idx] += r

    h_raw = (12.0 / (n * (n + 1.0))) * sum((rs ** 2) / len(g) for rs, g in zip(rank_sums, groups)) - 3.0 * (n + 1.0)
    h_adj = h_raw / tie_corr if tie_corr > 0 else h_raw
    df = len(groups) - 1
    # Exact chi-square survival for df=2 (exp(-h/2)) and Wilson-Hilferty for df=3+
    if df == 2:
        p_val = math.exp(-0.5 * h_adj)
    elif df == 1:
        p_val = math.erfc(math.sqrt(h_adj / 2.0))
    else:
        # Regularized upper incomplete gamma via exact series/continued fraction for integer/half-integer df/2
        p_val = _chi2_sf(h_adj, df)
    return {"H": round(h_adj, 4), "df": df, "p_approx": round(p_val, 6)}


def _chi2_sf(x: float, df: int) -> float:
    if x <= 0:
        return 1.0
    a = df / 2.0
    z = x / 2.0
    # For df=3 (a=1.5): exact closed form using erfc + sqrt
    if df == 3:
        return math.erfc(math.sqrt(z)) + math.sqrt(2.0 * x / math.pi) * math.exp(-z)
    # General series for regularized lower gamma P(a, z)
    term = 1.0 / a
    total = term
    for k in range(1, 200):
        term *= z / (a + k)
        total += term
        if abs(term) < 1e-14 * abs(total):
            break
    p_lower = total * math.exp(-z + a * math.log(z) - math.lgamma(a))
    return max(0.0, min(1.0, 1.0 - p_lower))


def run_audit_and_analysis() -> dict[str, Any]:
    errors: list[str] = []

    def check(cond: bool, msg: str) -> None:
        if not cond:
            errors.append(msg)

    # 1. File presence, row/col counts & SHA-256 verification
    tables: dict[str, tuple[list[str], list[dict[str, str]]]] = {}
    for fname, (exp_rows, exp_cols) in EXPECTED_TABLES.items():
        fpath = PKG_DIR / fname
        check(fpath.exists(), f"Missing table: {fname}")
        if fpath.exists():
            hdr, rows = load_csv(fname)
            tables[fname] = (hdr, rows)
            check(len(rows) == exp_rows, f"{fname}: expected {exp_rows} rows, got {len(rows)}")
            check(len(hdr) == exp_cols, f"{fname}: expected {exp_cols} cols, got {len(hdr)}")

    cs_path = PKG_DIR / "CHECKSUMS.sha256"
    check(cs_path.exists(), "Missing CHECKSUMS.sha256")
    sha_verified = 0
    if cs_path.exists():
        cs_lines = [ln.strip() for ln in cs_path.read_text(encoding="utf-8").splitlines() if ln.strip()]
        check(len(cs_lines) == 4, f"CHECKSUMS.sha256: expected 4 lines, got {len(cs_lines)}")
        for ln in cs_lines:
            parts = ln.split()
            check(len(parts) == 2, f"Malformed checksum line: {ln!r}")
            if len(parts) == 2:
                exp_hash, fname = parts
                actual_hash = hashlib.sha256((PKG_DIR / fname).read_bytes()).hexdigest()
                check(actual_hash == exp_hash, f"SHA-256 mismatch for {fname}")
                if actual_hash == exp_hash:
                    sha_verified += 1

    # 2. Scholarly prose hygiene & URL hygiene across all 4 tables
    stale_tokens = ("line 10e", "qualified loan/finance", "loan or finance companies are eligible")
    for fname, (hdr, rows) in tables.items():
        for idx, row in enumerate(rows):
            for col in hdr:
                val = row[col]
                check(val == val.strip(), f"{fname}[{idx}].{col}: leading/trailing whitespace")
                check("!" not in val, f"{fname}[{idx}].{col}: informal exclamation mark found")
                check("&amp;" not in val and "&lt;" not in val, f"{fname}[{idx}].{col}: HTML entity leakage")
                check(val.lower() not in {"null", "none", "nan", "undefined"}, f"{fname}[{idx}].{col}: sentinel string")
                low = val.lower()
                for bad in stale_tokens:
                    check(bad not in low, f"{fname}[{idx}].{col}: stale regulatory string {bad!r}")
            if "canonical_url" in row:
                check(row["canonical_url"].startswith("https://compbond.com/"), f"{fname}[{idx}]: bad canonical_url")
            for ucol in ("contractor_board_url", "official_agency_url"):
                if ucol in row and row[ucol]:
                    check(row[ucol].startswith("https://") or row[ucol].startswith("http://"), f"{fname}[{idx}].{ucol}: bad URL")

    # 3. 50-state referential integrity across Tables 1, 2, 3
    t1_rows = tables["state-contractor-license-bonds-2026.csv"][1]
    t2_rows = tables["state-auto-dealer-bonds-dmv-2026.csv"][1]
    t3_rows = tables["state-dmv-bonded-title-rules-2026.csv"][1]
    t4_rows = tables["federal-commercial-surety-statutes-2026.csv"][1]

    geo_maps = {}
    for fname, rows in [
        ("contractor", t1_rows),
        ("dealer", t2_rows),
        ("bonded_title", t3_rows),
    ]:
        gmap = {}
        for r in rows:
            sc = r["state_code"]
            check(sc in EXPECTED_50_FIPS, f"{fname}: unexpected state_code {sc}")
            check(r["state_fips"] == EXPECTED_50_FIPS.get(sc), f"{fname}[{sc}]: FIPS mismatch")
            check(r["iso_3166_2"] == f"US-{sc}", f"{fname}[{sc}]: ISO 3166-2 mismatch")
            gmap[sc] = (r["state_fips"], r["iso_3166_2"], r["state_name"], r["census_region"], r["census_division"])
        check(set(gmap.keys()) == set(EXPECTED_50_FIPS.keys()), f"{fname}: missing states")
        geo_maps[fname] = gmap
    check(geo_maps["contractor"] == geo_maps["dealer"] == geo_maps["bonded_title"], "Cross-table 50-state geo key drift")

    # 4. Table 1 numeric & underwriting invariants
    pct_states = []
    fixed_contractors = []
    for r in t1_rows:
        sc = r["state_code"]
        is_pct = parse_bool(r["is_percentage_based_bond"])
        base = parse_opt_int(r["contractor_bond_baseline_usd"])
        mn = parse_opt_int(r["contractor_bond_min_usd"])
        mx = parse_opt_int(r["contractor_bond_max_usd"])
        sp = parse_opt_int(r["contractor_bond_spread_usd"])
        pr = parse_opt_float(r["estimated_prime_annual_premium_usd"])
        sub = parse_opt_float(r["estimated_subprime_annual_premium_usd"])
        check(r["filing_channel_type"] in {"electronic", "hybrid", "mail_or_in_person"}, f"t1[{sc}]: bad filing channel")
        if is_pct:
            pct_states.append(sc)
            check(all(v is None for v in (base, mn, mx, sp, pr, sub)), f"t1[{sc}]: percentage bond must have null fixed-USD fields")
        else:
            check(all(v is not None for v in (base, mn, mx, sp, pr, sub)), f"t1[{sc}]: fixed bond missing numeric field")
            if all(v is not None for v in (base, mn, mx, sp, pr, sub)):
                check(0 < mn <= base <= mx, f"t1[{sc}]: min ({mn}) <= baseline ({base}) <= max ({mx}) violated")
                check(sp == mx - mn, f"t1[{sc}]: spread mismatch")
                check(math.isclose(pr, base * 0.01, abs_tol=0.01), f"t1[{sc}]: prime premium mismatch")
                check(math.isclose(sub, base * 0.075, abs_tol=0.01), f"t1[{sc}]: subprime premium mismatch")
                fixed_contractors.append((sc, r["census_region"], r["contractor_scope"], mn, base, mx, sp))
    check(pct_states == ["DE"], f"Expected only DE percentage-based contractor bond, got {pct_states}")

    # 5. Table 2 dealer invariants
    dealer_rows_num = []
    for r in t2_rows:
        sc = r["state_code"]
        base = int(r["dealer_bond_baseline_usd"])
        mn = int(r["dealer_bond_min_usd"])
        mx = int(r["dealer_bond_max_usd"])
        sp = int(r["dealer_bond_spread_usd"])
        pr = float(r["estimated_prime_annual_premium_usd"])
        sub = float(r["estimated_subprime_annual_premium_usd"])
        check(0 < mn <= base <= mx, f"t2[{sc}]: dealer min <= baseline <= max violated")
        check(sp == mx - mn, f"t2[{sc}]: dealer spread mismatch")
        check(math.isclose(pr, base * 0.01, abs_tol=0.01), f"t2[{sc}]: dealer prime premium mismatch")
        check(math.isclose(sub, base * 0.075, abs_tol=0.01), f"t2[{sc}]: dealer subprime premium mismatch")
        check(r["bond_continuity_type"] in {"continuous", "term_matched"}, f"t2[{sc}]: bad continuity type")
        check(r["license_renewal_cycle"] in {"annual", "biennial", "triennial", "continuous_indefinite"}, f"t2[{sc}]: bad renewal cycle")
        dealer_rows_num.append((sc, r["census_region"], mn, base, mx, sp))

    # 6. Table 3 bonded title invariants
    offered_count = 0
    for r in t3_rows:
        sc = r["state_code"]
        offered = parse_bool(r["bonded_title_offered"])
        mult = parse_opt_float(r["multiplier_numeric"])
        term = parse_opt_int(r["bond_term_years"])
        s10k = parse_opt_int(r["sample_10k_vehicle_bond_usd"])
        f10k = parse_opt_int(r["estimated_10k_vehicle_bond_fee_usd"])
        if offered:
            offered_count += 1
            check(mult in {1.0, 1.5, 2.0}, f"t3[{sc}]: unexpected multiplier {mult}")
            check(term in {3, 4, 5}, f"t3[{sc}]: unexpected bond_term_years {term}")
            check(s10k == round(10000 * mult), f"t3[{sc}]: sample_10k mismatch")
            check(f10k == max(100, round(s10k * 0.015)), f"t3[{sc}]: fee_10k mismatch")
        else:
            check(r["title_regime_category"] == "court_order_or_admin_only", f"t3[{sc}]: bad non-offered category")
            check(all(v is None for v in (mult, term, s10k, f10k)), f"t3[{sc}]: non-offered state must have null numeric fields")
    check(offered_count == 38, f"Expected 38 bonded-title states, got {offered_count}")

    # 7. Table 4 federal & landmark surety statutes invariants
    t4_ids = [r["statute_rule_id"] for r in t4_rows]
    check(len(set(t4_ids)) == 18, f"t4: expected 18 unique statute_rule_ids, got {len(set(t4_ids))}")
    for r in t4_rows:
        rid = r["statute_rule_id"]
        jc = r["jurisdiction_code"]
        if jc == "US":
            check(r["state_fips"] == "", f"t4[{rid}]: US federal rule must have null state_fips")
            check(r["iso_3166_2"] == "US", f"t4[{rid}]: US federal rule must have iso_3166_2=US")
        else:
            check(r["state_fips"] == EXPECTED_50_FIPS.get(jc), f"t4[{rid}]: state FIPS mismatch")
            check(r["iso_3166_2"] == f"US-{jc}", f"t4[{rid}]: ISO mismatch")
        fl = parse_opt_int(r["statutory_floor_usd"])
        cl = parse_opt_int(r["statutory_ceiling_usd"])
        if fl is not None and cl is not None:
            check(fl <= cl, f"t4[{rid}]: floor ({fl}) > ceiling ({cl})")

    # -----------------------------------------------------------------------
    # Empirical Findings & Statistical Summaries
    # -----------------------------------------------------------------------
    c_bases = sorted(x[4] for x in fixed_contractors)
    c_maxes = sorted(x[5] for x in fixed_contractors)
    d_bases = sorted(x[3] for x in dealer_rows_num)
    d_maxes = sorted(x[4] for x in dealer_rows_num)

    # Paired contractor vs dealer comparison across 49 fixed-dollar states
    d_by_sc = {x[0]: x for x in dealer_rows_num}
    paired_c = [x[4] for x in fixed_contractors]
    paired_d = [d_by_sc[x[0]][3] for x in fixed_contractors]
    paired_ratios = [d_by_sc[x[0]][3] / x[4] for x in fixed_contractors]
    dealer_exceeds_contractor = sum(1 for c_v, d_v in zip(paired_c, paired_d) if d_v > c_v)

    # Regional contractor & dealer comparisons + Kruskal-Wallis
    regions = ["Northeast", "Midwest", "South", "West"]
    c_by_reg: dict[str, list[float]] = defaultdict(list)
    d_by_reg: dict[str, list[float]] = defaultdict(list)
    for sc, reg, _scope, _mn, base, _mx, _sp in fixed_contractors:
        c_by_reg[reg].append(float(base))
    for sc, reg, _mn, base, _mx, _sp in dealer_rows_num:
        d_by_reg[reg].append(float(base))

    # Contractor scope comparison (Statewide vs Threshold-Based vs Trade / Local)
    c_by_scope: dict[str, list[float]] = defaultdict(list)
    for sc, _reg, scope, _mn, base, _mx, _sp in fixed_contractors:
        c_by_scope[scope].append(float(base))

    # Bonded title regime counts & regional adoption rates
    bt_regime_counts = Counter(r["title_regime_category"] for r in t3_rows)
    bt_by_region = {}
    for reg in regions:
        reg_rows = [r for r in t3_rows if r["census_region"] == reg]
        off = sum(1 for r in reg_rows if r["bonded_title_offered"] == "true")
        bt_by_region[reg] = {
            "states": len(reg_rows),
            "bonded_title_offered": off,
            "adoption_pct": round(100.0 * off / len(reg_rows), 1),
            "court_order_only": len(reg_rows) - off,
        }

    # Filing channel & workflow metrics
    filing_counts = Counter(r["filing_channel_type"] for r in t1_rows)
    cancel_counts = Counter(r["cancellation_notice_days"] or "not_fixed_days" for r in t1_rows)
    dealer_cycle_counts = Counter(r["license_renewal_cycle"] for r in t2_rows)

    summary = {
        "qa": {
            "passed": len(errors) == 0,
            "error_count": len(errors),
            "errors": errors,
            "tables_verified": len(EXPECTED_TABLES),
            "total_rows": sum(len(tables[f][1]) for f in EXPECTED_TABLES),
            "total_columns": sum(len(tables[f][0]) for f in EXPECTED_TABLES),
            "sha256_verified": f"{sha_verified}/4",
        },
        "contractor_bonds_49_fixed_states": {
            "n_fixed_dollar": len(fixed_contractors),
            "percentage_formula_states": pct_states,
            "baseline_median_usd": round(statistics.median(c_bases), 2),
            "baseline_mean_usd": round(statistics.mean(c_bases), 2),
            "baseline_iqr_usd": [round(percentile(c_bases, 25), 2), round(percentile(c_bases, 75), 2)],
            "baseline_min_usd": min(c_bases),
            "baseline_max_usd": max(c_bases),
            "ceiling_max_usd": max(c_maxes),
            "top_ceilings": sorted(
                [(x[0], x[5]) for x in fixed_contractors], key=lambda t: (-t[1], t[0])
            )[:6],
            "filing_channels": dict(filing_counts),
            "cancellation_notice_days": dict(cancel_counts),
            "has_nonresident_tax_bond_states": sum(1 for r in t1_rows if r["has_nonresident_tax_bond"] == "true"),
            "has_municipal_addon_states": sum(1 for r in t1_rows if r["has_municipal_addon_bonds"] == "true"),
            "scope_medians_usd": {k: round(statistics.median(v), 2) for k, v in c_by_scope.items()},
            "scope_means_usd": {k: round(statistics.mean(v), 2) for k, v in c_by_scope.items()},
            "scope_kruskal_wallis": kruskal_wallis_h([c_by_scope["Statewide"], c_by_scope["Threshold-Based"], c_by_scope["Trade / Local"]]),
            "region_kruskal_wallis": kruskal_wallis_h([c_by_reg[r] for r in regions]),
        },
        "auto_dealer_bonds_50_states": {
            "n": len(dealer_rows_num),
            "baseline_median_usd": round(statistics.median(d_bases), 2),
            "baseline_mean_usd": round(statistics.mean(d_bases), 2),
            "baseline_iqr_usd": [round(percentile(d_bases, 25), 2), round(percentile(d_bases, 75), 2)],
            "baseline_min_usd": min(d_bases),
            "baseline_max_usd": max(d_bases),
            "ceiling_max_usd": max(d_maxes),
            "top_ceilings": sorted(
                [(x[0], x[4]) for x in dealer_rows_num], key=lambda t: (-t[1], t[0])
            )[:6],
            "tiered_states": sum(1 for r in t2_rows if r["is_license_or_volume_tiered"] == "true"),
            "continuous_bond_states": sum(1 for r in t2_rows if r["bond_continuity_type"] == "continuous"),
            "prelicensing_course_states": sum(1 for r in t2_rows if r["requires_prelicensing_course"] == "true"),
            "dealer_liability_insurance_states": sum(1 for r in t2_rows if r["mentions_dealer_liability_insurance"] == "true"),
            "license_renewal_cycles": dict(dealer_cycle_counts),
            "region_medians_usd": {r: round(statistics.median(d_by_reg[r]), 2) for r in regions},
            "region_means_usd": {r: round(statistics.mean(d_by_reg[r]), 2) for r in regions},
            "region_kruskal_wallis": kruskal_wallis_h([d_by_reg[r] for r in regions]),
        },
        "cross_bond_asymmetry_49_states": {
            "dealer_exceeds_contractor_states": dealer_exceeds_contractor,
            "dealer_exceeds_contractor_pct": round(100.0 * dealer_exceeds_contractor / len(fixed_contractors), 1),
            "median_dealer_to_contractor_ratio": round(statistics.median(paired_ratios), 2),
            "mean_dealer_to_contractor_ratio": round(statistics.mean(paired_ratios), 2),
            "pearson_r_contractor_vs_dealer": round(pearson_r(paired_c, paired_d), 4),
            "spearman_rho_contractor_vs_dealer": round(spearman_rho(paired_c, paired_d), 4),
        },
        "dmv_bonded_title_50_states": {
            "offered_states": offered_count,
            "court_order_only_states": 50 - offered_count,
            "regime_counts": dict(bt_regime_counts),
            "term_years_counts": dict(Counter(r["bond_term_years"] or "not_offered" for r in t3_rows)),
            "regional_adoption": bt_by_region,
            "certified_mail_states_among_offered": sum(
                1 for r in t3_rows if r["bonded_title_offered"] == "true" and r["mentions_certified_mail_notice"] == "true"
            ),
            "age_or_value_exemption_states_among_offered": sum(
                1 for r in t3_rows if r["bonded_title_offered"] == "true" and r["has_classic_or_low_value_exemption"] == "true"
            ),
        },
        "federal_and_landmark_statutes": {
            "total_rules": len(t4_rows),
            "federal_rules": sum(1 for r in t4_rows if r["jurisdiction_code"] == "US"),
            "landmark_state_rules": sum(1 for r in t4_rows if r["jurisdiction_code"] != "US"),
            "domains": dict(Counter(r["surety_domain"] for r in t4_rows)),
            "timed_enforcement_clocks": [
                {
                    "id": r["statute_rule_id"],
                    "days": int(r["statutory_deadline_days"]),
                    "unit": r["deadline_day_type"],
                    "floor_usd": parse_opt_int(r["statutory_floor_usd"]),
                }
                for r in t4_rows
                if r["statutory_deadline_days"] != ""
            ],
        },
    }
    return summary


def main() -> int:
    parser = argparse.ArgumentParser(description="CompBond Vertical #3 QA & Empirical Analyzer")
    parser.add_argument("--json", action="store_true", help="Emit machine-readable JSON summary.")
    args = parser.parse_args()

    res = run_audit_and_analysis()
    if args.json:
        print(json.dumps(res, indent=2, ensure_ascii=False))
    else:
        qa = res["qa"]
        print("=" * 78)
        print("COMPBOND VERTICAL #3 — 50-STATE SURETY & DMV REGULATORY QA AUDITOR")
        print("=" * 78)
        print(
            f"QA Status : {'PASS' if qa['passed'] else 'FAIL'} | "
            f"{qa['tables_verified']} tables | {qa['total_rows']} rows | "
            f"{qa['total_columns']} cols | SHA-256: {qa['sha256_verified']}"
        )
        if not qa["passed"]:
            for err in qa["errors"]:
                print(f"  [ERROR] {err}", file=sys.stderr)
            return 1

        cb = res["contractor_bonds_49_fixed_states"]
        ad = res["auto_dealer_bonds_50_states"]
        xa = res["cross_bond_asymmetry_49_states"]
        bt = res["dmv_bonded_title_50_states"]
        fd = res["federal_and_landmark_statutes"]

        print("\n[1] 50-State Contractor License Bonds (49 Fixed-USD + DE 6% Formula)")
        print(f"  Baseline Median / Mean : ${cb['baseline_median_usd']:,.0f} / ${cb['baseline_mean_usd']:,.0f} (IQR ${cb['baseline_iqr_usd'][0]:,.0f}–${cb['baseline_iqr_usd'][1]:,.0f})")
        print(f"  Statutory Ceiling Max  : ${cb['ceiling_max_usd']:,.0f} | Top 6: {cb['top_ceilings']}")
        print(f"  Scope Medians          : {cb['scope_medians_usd']} | KW H={cb['scope_kruskal_wallis']['H']} (p={cb['scope_kruskal_wallis']['p_approx']})")
        print(f"  Filing Channels        : {cb['filing_channels']} | Non-res tax bond states: {cb['has_nonresident_tax_bond_states']}/50")

        print("\n[2] 50-State Auto Dealer DMV Surety Bonds")
        print(f"  Baseline Median / Mean : ${ad['baseline_median_usd']:,.0f} / ${ad['baseline_mean_usd']:,.0f} (IQR ${ad['baseline_iqr_usd'][0]:,.0f}–${ad['baseline_iqr_usd'][1]:,.0f})")
        print(f"  Statutory Ceiling Max  : ${ad['ceiling_max_usd']:,.0f} | Top 6: {ad['top_ceilings']}")
        print(f"  Region Means           : {ad['region_means_usd']} | KW H={ad['region_kruskal_wallis']['H']} (p={ad['region_kruskal_wallis']['p_approx']})")
        print(f"  Tiered: {ad['tiered_states']}/50 | Continuous: {ad['continuous_bond_states']}/50 | Pre-Licensing Course: {ad['prelicensing_course_states']}/50")

        print("\n[3] Intra-State Asymmetry: Auto Dealer vs. Contractor Penal Sums (n=49)")
        print(f"  Dealer > Contractor    : {xa['dealer_exceeds_contractor_states']}/49 states ({xa['dealer_exceeds_contractor_pct']}%)")
        print(f"  Median / Mean Ratio    : {xa['median_dealer_to_contractor_ratio']}x / {xa['mean_dealer_to_contractor_ratio']}x")
        print(f"  Cross-Bond Correlation : Pearson r={xa['pearson_r_contractor_vs_dealer']}, Spearman rho={xa['spearman_rho_contractor_vs_dealer']}")

        print("\n[4] 50-State DMV Bonded Vehicle Title Regimes")
        print(f"  Offered vs Court-Only  : {bt['offered_states']}/50 offered ({bt['offered_states']*2}%) vs {bt['court_order_only_states']}/50 court/admin only")
        print(f"  Regime Split           : {bt['regime_counts']} | Term Years: {bt['term_years_counts']}")
        reg_fmt = {k: f"{v['bonded_title_offered']}/{v['states']} ({v['adoption_pct']}%)" for k, v in bt["regional_adoption"].items()}
        print(f"  Regional Adoption      : {reg_fmt}")

        print("\n[5] Federal & Landmark Commercial Surety Statutes")
        print(f"  Total Rules            : {fd['total_rules']} ({fd['federal_rules']} US Federal + {fd['landmark_state_rules']} Landmark State)")
        clock_str = ", ".join(f"{c['id']}={c['days']}d" for c in fd["timed_enforcement_clocks"])
        print(f"  Timed Clocks           : {len(fd['timed_enforcement_clocks'])} rules ({clock_str})")

    return 0 if res["qa"]["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
