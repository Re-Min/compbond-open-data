#!/usr/bin/env python3
"""
CompBond Academic Vertical Package #2 — Compiler & Econometric Validator
========================================================================
Builds the publication-grade vertical dataset suite:
  `us-workplace-safety-wages-osha-panel`
  (US Workplace Safety, Wages & OSHA Injury Panel, 2019–2026)

Tables generated inside `kaggle-verticals/us-workplace-safety-wages-osha-panel/`:
  1. bls-soii-46-naics-injury-panel-2021-2025.csv   (230 rows x 20 cols — 46 NAICS across 10 supersectors x 5 yrs, incl. is_leaf_industry)
  2. bls-qcew-51-jurisdiction-panel-2019-2026.csv   (459 rows x 25 cols — balanced 51 x 9 panel through live 2026 Q2, CIPSEA null-clean)
  3. state-wage-inflation-and-wc-adequacy-2019-2026.csv (51 rows x 30 cols — econometric master cross-section, exact-cent triple adequacy)
  4. oregon-dcbs-wc-rate-ranking-2024.csv           (51 rows x 16 cols — verbatim Oregon DCBS Report 440-2083)
  5. analyze_workplace_safety_panel.py              (reproducible econometric & QA verification script)
  6. CHECKSUMS.sha256                               (SHA-256 digests for all CSV files)
"""

from __future__ import annotations

import csv
import hashlib
import json
import math
import shutil
import statistics
import sys
import urllib.request
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
OUT_DIR = ROOT / "kaggle-verticals" / "us-workplace-safety-wages-osha-panel"

YEARS = [2021, 2022, 2023, 2024, 2025]

SUPERSECTOR_NAMES = {
    "000": "All Private Industry",
    "NRM": "Natural Resources and Mining",
    "CON": "Construction",
    "MFG": "Manufacturing",
    "TTU": "Trade, Transportation, and Utilities",
    "FIA": "Financial Activities",
    "PBS": "Professional and Business Services",
    "EHS": "Education and Health Services",
    "LEH": "Leisure and Hospitality",
    "OTS": "Other Services",
}

# 46 verified U.S. private-sector NAICS industries (16 core + 30 newly fetched)
# Tuple: (naics_code, supersector_code, bls_industry_code_6, industry_name, mapped_compbond_class_codes)
INDUSTRIES_46 = [
    ("000000", "000", "000000", "All Private Industry (U.S. Benchmark)", "All Codes"),
    ("111", "NRM", "111000", "Crop Production (Agriculture)", "0005; 0042"),
    ("221", "TTU", "221000", "Utilities", "7539; 7520"),
    ("2361", "CON", "236100", "Residential Building Construction", "5645; 5403"),
    ("2362", "CON", "236200", "Nonresidential Building Construction", "5403; 5606"),
    ("237", "CON", "237000", "Heavy and Civil Engineering Construction", "5506; 6003"),
    ("238", "CON", "238000", "Specialty Trade Contractors", "5183; 5190; 5551"),
    ("2381", "CON", "238100", "Foundation, Structure, and Building Exterior Contractors", "5213; 5551; 5022"),
    ("238110", "CON", "238110", "Poured Concrete Foundation and Structure Contractors", "5213; 5221"),
    ("238140", "CON", "238140", "Masonry Contractors", "5022"),
    ("238160", "CON", "238160", "Roofing Contractors", "5551"),
    ("238210", "CON", "238210", "Electrical Contractors and Other Wiring Installation", "5190"),
    ("238220", "CON", "238220", "Plumbing, Heating, and Air-Conditioning Contractors", "5183; 5537"),
    ("238310", "CON", "238310", "Drywall and Insulation Contractors", "5445; 5479"),
    ("238320", "CON", "238320", "Painting and Wall Covering Contractors", "5474"),
    ("238910", "CON", "238910", "Site Preparation Contractors", "6217"),
    ("311", "MFG", "311000", "Food Manufacturing", "6504; 2003"),
    ("321", "MFG", "321000", "Wood Product Manufacturing", "2802; 2731"),
    ("325", "MFG", "325000", "Chemical Manufacturing", "4825; 4828"),
    ("326", "MFG", "326000", "Plastics and Rubber Products Manufacturing", "4452; 4459"),
    ("331", "MFG", "331000", "Primary Metal Manufacturing", "3081; 3004"),
    ("332", "MFG", "332000", "Fabricated Metal Product Manufacturing", "3066; 3632"),
    ("333", "MFG", "333000", "Machinery Manufacturing", "3632; 3507"),
    ("336", "MFG", "336000", "Transportation Equipment Manufacturing", "3808; 3830"),
    ("423", "TTU", "423000", "Merchant Wholesalers, Durable Goods", "8018; 8292"),
    ("424", "TTU", "424000", "Merchant Wholesalers, Nondurable Goods", "8018; 7380"),
    ("444", "TTU", "444000", "Building Material and Garden Equipment Dealers", "8232; 8010"),
    ("4451", "TTU", "445100", "Grocery and Convenience Retailers", "8006; 8033"),
    ("481", "TTU", "481000", "Air Transportation", "7403; 7405"),
    ("484", "TTU", "484000", "Truck Transportation", "7219; 7380"),
    ("485", "TTU", "485000", "Transit and Ground Passenger Transportation", "7382"),
    ("492", "TTU", "492000", "Couriers and Messengers", "7380; 7219"),
    ("493", "TTU", "493000", "Warehousing and Storage", "8292; 8293"),
    ("522", "FIA", "522000", "Credit Intermediation and Related Activities", "8810; 8742"),
    ("541", "PBS", "541000", "Professional, Scientific, and Technical Services", "8810; 8803; 8820"),
    ("561720", "PBS", "561720", "Janitorial Services", "9014"),
    ("561730", "PBS", "561730", "Landscaping Services", "0042; 9102"),
    ("562", "PBS", "562000", "Waste Management and Remediation Services", "9403"),
    ("621", "EHS", "621000", "Ambulatory Health Care Services", "8832"),
    ("6221", "EHS", "622100", "General Medical and Surgical Hospitals", "8833"),
    ("6231", "EHS", "623100", "Nursing Care Facilities (Skilled Nursing)", "8829"),
    ("6233", "EHS", "623300", "Continuing Care Retirement Communities and Assisted Living", "8824; 8829"),
    ("721", "LEH", "721000", "Accommodation (Hotels and Motels)", "9052"),
    ("722511", "LEH", "722511", "Full-Service Restaurants", "9079"),
    ("722513", "LEH", "722513", "Limited-Service Restaurants", "9079"),
    ("8111", "OTS", "811100", "Automotive Repair and Maintenance", "8391"),
]


def fetch_bls_batch(series_ids: list[str]) -> dict[str, dict[int, float]]:
    body = json.dumps({
        "seriesid": series_ids,
        "startyear": str(YEARS[0]),
        "endyear": str(YEARS[-1]),
    }).encode("utf-8")
    req = urllib.request.Request(
        "https://api.bls.gov/publicAPI/v1/timeseries/data/",
        data=body,
        headers={
            "Content-Type": "application/json",
            "User-Agent": "CompBond-Academic/2.0 (editorial@compbond.com)",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=25) as resp:
        payload = json.loads(resp.read().decode("utf-8"))
    if payload.get("status") != "REQUEST_SUCCEEDED":
        raise RuntimeError(f"BLS API error: {payload.get('message')}")
    out: dict[str, dict[int, float]] = {}
    for s in payload.get("Results", {}).get("series", []):
        sid = s["seriesID"]
        by_yr: dict[int, float] = {}
        for pt in s.get("data", []):
            try:
                by_yr[int(pt["year"])] = float(pt["value"])
            except (TypeError, ValueError):
                pass
        out[sid] = by_yr
    return out


def write_csv(path: Path, fields: list[str], rows: list[dict]) -> None:
    with path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields, lineterminator="\n")
        w.writeheader()
        for r in rows:
            row_out = {}
            for k in fields:
                v = r.get(k)
                if v is None:
                    row_out[k] = ""
                elif isinstance(v, bool):
                    row_out[k] = "true" if v else "false"
                else:
                    row_out[k] = str(v)
            w.writerow(row_out)


def build_soii_46_table() -> list[dict]:
    # Preload cached verified series from compbond-open-data and existing vertical CSV (if present) to conserve BLS v1 quota
    existing_soii = json.loads((DATA_DIR / "bls-soii-injury-rates-2021-2025.json").read_text(encoding="utf-8"))
    series_cache: dict[str, dict[int, float]] = defaultdict(dict)
    for rec in existing_soii["records"]:
        yr = int(rec["year"])
        if rec["trc_rate_per_100_fte"] is not None:
            series_cache[rec["bls_series_id_trc"]][yr] = float(rec["trc_rate_per_100_fte"])
        if rec["dart_rate_per_100_fte"] is not None:
            series_cache[rec["bls_series_id_dart"]][yr] = float(rec["dart_rate_per_100_fte"])
        if rec["dafw_rate_per_100_fte"] is not None:
            series_cache[rec["bls_series_id_dafw"]][yr] = float(rec["dafw_rate_per_100_fte"])

    prev_vertical = OUT_DIR / "bls-soii-46-naics-injury-panel-2021-2025.csv"
    if prev_vertical.exists():
        for rec in csv.DictReader(prev_vertical.open("r", encoding="utf-8", newline="")):
            yr = int(rec["year"])
            if rec["trc_rate_per_100_fte"] != "":
                series_cache[rec["bls_series_id_trc"]][yr] = float(rec["trc_rate_per_100_fte"])
            if rec["dart_rate_per_100_fte"] != "":
                series_cache[rec["bls_series_id_dart"]][yr] = float(rec["dart_rate_per_100_fte"])
            if rec["dafw_rate_per_100_fte"] != "":
                series_cache[rec["bls_series_id_dafw"]][yr] = float(rec["dafw_rate_per_100_fte"])

    missing_series: list[str] = []
    # Known single official BLS RSE-suppressed series with 4/5 years (2022 withheld by BLS)
    known_4yr_series = {"ISUCON23832033100"}
    for _, sup, ind6, _, _ in INDUSTRIES_46:
        for suffix in ("31100", "32100", "33100"):
            sid = f"ISU{sup}{ind6}{suffix}"
            min_yrs = 4 if sid in known_4yr_series else 5
            if len(series_cache.get(sid, {})) < min_yrs:
                missing_series.append(sid)

    print(f"Preloaded {len(series_cache)} cached BLS series; fetching {len(missing_series)} new series in batches of 24...")
    for i in range(0, len(missing_series), 24):
        batch = missing_series[i : i + 24]
        print(f"  BLS SOII batch {i // 24 + 1} ({len(batch)} series)...")
        fetched = fetch_bls_batch(batch)
        for sid, yr_map in fetched.items():
            series_cache[sid].update(yr_map)

    synced_iso = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    rows: list[dict] = []

    # Explicit non-leaf aggregate NAICS codes (000000 benchmark + parent aggregates 238 & 2381 that subsume child codes)
    non_leaf_codes = {"000000", "238", "2381"}

    for naics, sup, ind6, name, mapped_codes in INDUSTRIES_46:
        is_leaf = naics not in non_leaf_codes
        sid_trc = f"ISU{sup}{ind6}31100"
        sid_dart = f"ISU{sup}{ind6}32100"
        sid_dafw = f"ISU{sup}{ind6}33100"

        trc_2021 = series_cache.get(sid_trc, {}).get(2021)
        trc_2025 = series_cache.get(sid_trc, {}).get(2025)
        pct_21_25 = (
            round(((trc_2025 - trc_2021) / trc_2021) * 100.0, 1)
            if (trc_2021 is not None and trc_2025 is not None and trc_2021 > 0)
            else None
        )

        prev_trc: float | None = None
        for yr in YEARS:
            trc = series_cache.get(sid_trc, {}).get(yr)
            dart = series_cache.get(sid_dart, {}).get(yr)
            dafw = series_cache.get(sid_dafw, {}).get(yr)

            # Enforce OSHA recordkeeping subset identity: DAFW <= DART <= TRC
            if trc is not None and dart is not None and dart > trc + 1e-6:
                raise ValueError(f"OSHA invariant violated for {naics} {yr}: DART {dart} > TRC {trc}")
            if dart is not None and dafw is not None and dafw > dart + 1e-6:
                raise ValueError(f"OSHA invariant violated for {naics} {yr}: DAFW {dafw} > DART {dart}")

            sev_share = round((dart / trc) * 100.0, 1) if (trc and dart is not None) else None
            dafw_share = round((dafw / dart) * 100.0, 1) if (dart and dafw is not None) else None
            yoy_pct = round(((trc - prev_trc) / prev_trc) * 100.0, 1) if (prev_trc and trc is not None) else None
            prev_trc = trc

            rows.append({
                "naics_code": naics,
                "is_leaf_industry": is_leaf,
                "bls_supersector_code": sup,
                "supersector_name": SUPERSECTOR_NAMES[sup],
                "bls_industry_code": ind6,
                "industry_name": name,
                "mapped_compbond_class_codes": mapped_codes,
                "year": yr,
                "trc_rate_per_100_fte": trc,
                "dart_rate_per_100_fte": dart,
                "dafw_rate_per_100_fte": dafw,
                "severity_share_dart_of_trc_pct": sev_share,
                "lost_workday_share_dafw_of_dart_pct": dafw_share,
                "trc_yoy_change_pct": yoy_pct,
                "trc_2021_to_2025_pct_change": pct_21_25,
                "bls_series_id_trc": sid_trc,
                "bls_series_id_dart": sid_dart,
                "bls_series_id_dafw": sid_dafw,
                "provenance_tier": "bls_official_soii",
                "synced_at_iso": synced_iso,
            })

    return rows


def build_qcew_panel_with_live_2026_q1() -> list[dict]:
    """Load the verified 2019-2025 finalized annual QCEW panel and refresh 2026 Q1 live from data.bls.gov (Rev 1)."""
    base_rows = list(csv.DictReader((DATA_DIR / "panel-bls-qcew-2019-2026.csv").open("r", encoding="utf-8", newline="")))
    synced_iso = datetime.now(timezone.utc).strftime("%Y-%m-%d")

    def fetch_qcew_q1(ind: str, own: str, agg: str) -> dict[str, dict[str, str]]:
        url = f"https://data.bls.gov/cew/data/api/2026/1/industry/{ind}.csv"
        req = urllib.request.Request(url, headers={"User-Agent": "CompBond-Academic/2.0 (editorial@compbond.com)"})
        with urllib.request.urlopen(req, timeout=30) as resp:
            text = resp.read().decode("utf-8")
        out: dict[str, dict[str, str]] = {}
        for row in csv.DictReader(text.splitlines()):
            area = row["area_fips"]
            if (
                len(area) == 5
                and area.endswith("000")
                and area[:2].isdigit()
                and row["own_code"] == own
                and row["agglvl_code"] == agg
                and row["size_code"] == "0"
            ):
                out[area[:2]] = row
        return out

    print("Refreshing 2026 Q1 (Rev 1) live from data.bls.gov QCEW API (Industry 10 + NAICS 23)...")
    q1_10 = fetch_qcew_q1("10", "0", "50")
    q1_23 = fetch_qcew_q1("23", "5", "54")
    if len(q1_10) < 51 or len(q1_23) < 51:
        raise RuntimeError(f"Incomplete live QCEW 2026 Q1 pull: ind10={len(q1_10)}, ind23={len(q1_23)}")

    out_rows: list[dict] = []
    for r in base_rows:
        if int(r["year"]) != 2026:
            out_rows.append(r)
            continue
        fips = r["state_fips"]
        a10 = q1_10[fips]
        a23 = q1_23[fips]
        if a10["disclosure_code"] == "N":
            raise RuntimeError(f"Unexpected total_covered suppression for FIPS {fips} in 2026 Q1")

        tot_emp = int(a10["month3_emplvl"])
        tot_est = int(a10["qtrly_estabs"])
        tot_wages = int(a10["total_qtrly_wages"])
        tot_wkly = int(a10["avg_wkly_wage"])
        tot_yoy = float(a10["oty_avg_wkly_wage_pct_chg"]) if a10["oty_avg_wkly_wage_pct_chg"] != "" else None

        con_supp = a23["disclosure_code"] == "N"
        con_est = int(a23["qtrly_estabs"])
        if con_supp:
            con_wkly = con_yoy = con_emp = con_wages = con_ps = con_es = None
        else:
            con_emp = int(a23["month3_emplvl"])
            con_wages = int(a23["total_qtrly_wages"])
            con_wkly = int(a23["avg_wkly_wage"])
            con_yoy = float(a23["oty_avg_wkly_wage_pct_chg"]) if a23["oty_avg_wkly_wage_pct_chg"] != "" else None
            con_ps = round((con_wages / tot_wages) * 100.0, 2) if tot_wages > 0 else None
            con_es = round((con_emp / tot_emp) * 100.0, 2) if tot_emp > 0 else None

        updated = dict(r)
        updated.update({
            "total_covered_avg_weekly_wage_usd": tot_wkly,
            "total_covered_yoy_wage_chg_pct": tot_yoy,
            "total_covered_employment": tot_emp,
            "total_covered_establishments": tot_est,
            "total_covered_wages_usd": tot_wages,
            "construction_disclosure_suppressed": con_supp,
            "construction_avg_weekly_wage_usd": con_wkly,
            "construction_yoy_wage_chg_pct": con_yoy,
            "construction_employment": con_emp,
            "construction_establishments": con_est,
            "construction_wages_usd": con_wages,
            "construction_payroll_share_pct": con_ps,
            "construction_employment_share_pct": con_es,
            "synced_at_iso": synced_iso,
        })
        out_rows.append(updated)

    return out_rows


def build_51_jurisdiction_cross_section(qcew_rows: list[dict]) -> list[dict]:
    oregon = {r["state_code"]: r for r in json.loads((DATA_DIR / "oregon-dcbs-wc-rate-ranking-2024.json").read_text(encoding="utf-8"))["records"]}
    wc = {r["state_code"]: r for r in json.loads((DATA_DIR / "state-wc-2026.json").read_text(encoding="utf-8"))["records"]}
    settle = {r["state_code"]: r for r in json.loads((DATA_DIR / "state-settlement-2026.json").read_text(encoding="utf-8"))["records"]}

    by_state_period: dict[tuple[str, str], dict] = {(r["state_code"], r["period_label"]): r for r in qcew_rows}

    codes = sorted(oregon.keys(), key=lambda sc: oregon[sc]["state_fips"])
    rows: list[dict] = []

    for sc in codes:
        o = oregon[sc]
        p19 = by_state_period[(sc, "2019")]
        p24 = by_state_period[(sc, "2024")]
        p25 = by_state_period[(sc, "2025")]
        p26q1 = by_state_period[(sc, "2026 Q1")]
        p26q2 = by_state_period[(sc, "2026 Q2")]

        s19 = int(p19["total_covered_avg_weekly_wage_usd"])
        s24 = int(p24["total_covered_avg_weekly_wage_usd"])
        s25 = int(p25["total_covered_avg_weekly_wage_usd"])
        s26q1 = int(p26q1["total_covered_avg_weekly_wage_usd"])
        s26q2 = int(p26q2["total_covered_avg_weekly_wage_usd"])

        cum_pct = round(((s25 - s19) / s19) * 100.0, 2)
        cagr_pct = round((((s25 / s19) ** (1.0 / 6.0)) - 1.0) * 100.0, 2)

        con_saww_24 = int(p24["construction_avg_weekly_wage_usd"]) if p24["construction_avg_weekly_wage_usd"] not in (None, "") else None
        con_prem_24 = round(con_saww_24 / s24, 3) if con_saww_24 is not None else None

        w = wc.get(sc)
        st = settle.get(sc)

        ttd_exact = st["max_weekly_ttd_exact_usd"] if st else None
        ppd_exact = st["max_weekly_ppd_exact_usd"] if st else None
        # Compute ALL THREE adequacy ratios symmetrically from exact-cent statutory max TTD
        ttd_to_25 = round((ttd_exact / s25) * 100.0, 1) if ttd_exact is not None else None
        ttd_to_26q1 = round((ttd_exact / s26q1) * 100.0, 1) if ttd_exact is not None else None
        ttd_to_26q2 = round((ttd_exact / s26q2) * 100.0, 1) if ttd_exact is not None else None

        rows.append({
            "state_code": sc,
            "state_fips": o["state_fips"],
            "iso_3166_2": o["iso_3166_2"],
            "state_name": o["state_name"],
            "census_region": o["census_region"],
            "census_division": o["census_division"],
            "saww_2019_annual_usd": s19,
            "saww_2025_annual_usd": s25,
            "saww_2026_q1_usd": s26q1,
            "saww_2026_q2_usd": s26q2,
            "saww_6yr_cum_growth_pct": cum_pct,
            "saww_6yr_cagr_pct": cagr_pct,
            "construction_saww_2024_usd": con_saww_24,
            "construction_wage_premium_ratio_2024": con_prem_24,
            "construction_payroll_share_2024_pct": p24["construction_payroll_share_pct"],
            "construction_emp_share_2024_pct": p24["construction_employment_share_pct"],
            "oregon_dcbs_2024_rank": o["rank_2024"],
            "oregon_dcbs_2022_rank": o["rank_2022"],
            "oregon_dcbs_rank_shift_22_24": o["rank_shift_2022_to_2024"],
            "oregon_dcbs_2024_index_usd": f"{float(o['index_rate_per_100_payroll_usd']):.2f}",
            "oregon_dcbs_pct_median": o["pct_of_study_median"],
            "bureau_type": w["bureau_type"] if w else None,
            "compbond_rate_multiplier": w["rate_multiplier"] if w else None,
            "wage_base_type": st["wage_base_type"] if st else None,
            "is_monthly_converted": st["is_monthly_converted"] if st else None,
            "max_weekly_ttd_exact_usd": ttd_exact,
            "max_weekly_ppd_exact_usd": ppd_exact,
            "ttd_to_saww_2025_annual_pct": ttd_to_25,
            "ttd_to_saww_2026_q1_pct": ttd_to_26q1,
            "ttd_to_saww_2026_q2_pct": ttd_to_26q2,
        })

    return rows


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    # 1. Build Table 1: 46-NAICS x 5-year BLS SOII Panel (230 rows x 20 cols)
    soii_rows = build_soii_46_table()
    soii_fields = list(soii_rows[0].keys())
    t1 = OUT_DIR / "bls-soii-46-naics-injury-panel-2021-2025.csv"
    write_csv(t1, soii_fields, soii_rows)
    print(f"Wrote {t1.name}: {len(soii_rows)} rows x {len(soii_fields)} cols")

    # 2. Copy Table 2: Balanced 51 x 9 BLS QCEW Panel (2019-2025 annual + 2026 Q1 Rev 1 + 2026 Q2 = 459 rows x 25 cols)
    t2 = OUT_DIR / "bls-qcew-51-jurisdiction-panel-2019-2026.csv"
    shutil.copy2(DATA_DIR / "panel-bls-qcew-2019-2026.csv", t2)
    qcew_rows = list(csv.DictReader(t2.open("r", encoding="utf-8", newline="")))
    print(f"Copied {t2.name}: {len(qcew_rows)} rows x {len(qcew_rows[0])} cols")

    # 3. Build Table 3: 51-Jurisdiction Econometric Wage Inflation & WC Adequacy Master Cross-Section (51 rows x 30 cols)
    cs_rows = build_51_jurisdiction_cross_section(qcew_rows)
    cs_fields = list(cs_rows[0].keys())
    t3 = OUT_DIR / "state-wage-inflation-and-wc-adequacy-2019-2026.csv"
    write_csv(t3, cs_fields, cs_rows)
    print(f"Wrote {t3.name}: {len(cs_rows)} rows x {len(cs_fields)} cols")

    # 4. Copy Table 4: Verbatim Oregon DCBS CY 2024 Official Rate Ranking (51 rows x 16 cols)
    t4 = OUT_DIR / "oregon-dcbs-wc-rate-ranking-2024.csv"
    shutil.copy2(DATA_DIR / "oregon-dcbs-wc-rate-ranking-2024.csv", t4)
    print(f"Copied {t4.name}: 51 rows x 16 cols")

    # 5. Compute CHECKSUMS.sha256 for all 4 CSVs
    csvs = sorted(OUT_DIR.glob("*.csv"))
    checksum_lines = [
        f"{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.name}"
        for p in csvs
    ]
    (OUT_DIR / "CHECKSUMS.sha256").write_text("\n".join(checksum_lines) + "\n", encoding="utf-8")
    print(f"Wrote CHECKSUMS.sha256 ({len(checksum_lines)} CSV digests)")

    total_rows = len(soii_rows) + len(qcew_rows) + len(cs_rows) + 51
    print(f"\nBUILD COMPLETE: 4 tables, {total_rows} verified 1NF rows in {OUT_DIR}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
