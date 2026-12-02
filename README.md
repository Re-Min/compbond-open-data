# CompBond Open Data — 2026 US Workers' Compensation, Surety Bond & Federal Statutory Datasets

[![License: CC BY 4.0](https://img.shields.io/badge/License-CC%20BY%204.0-emerald.svg)](https://creativecommons.org/licenses/by/4.0/)
[![Release](https://img.shields.io/badge/Release-v2026.12.1-0f2942.svg)](https://github.com/Re-Min/compbond-open-data/releases)
[![Schema](https://img.shields.io/badge/JSON%20Schema-Draft%202020--12-blue.svg)](schemas/)
[![Frictionless Data Package](https://img.shields.io/badge/Frictionless-Data%20Package-orange.svg)](datapackage.json)
[![SHA-256](https://img.shields.io/badge/SHA--256-Verified-16a34a.svg)](CHECKSUMS.sha256)
[![FAIR Compliant](https://img.shields.io/badge/FAIR-Findable%20%7C%20Accessible%20%7C%20Interoperable%20%7C%20Reusable-teal.svg)](METHODOLOGY.md)

Publication-grade, strictly **First Normal Form (`1NF`)** open reference datasets covering **50 core US workers' compensation class code benchmarks**, **all 50 US states' rating bureaus, primary statutes, ghost policy rules, surety bond statutory limits, and active 2026 weekly TTD/PPD benefit ceilings**, plus **9 core US federal and UK statutory programs** — maintained by [**CompBond**](https://compbond.com) (published by Prepflora Ltd, UK Company No. [17274007](https://find-and-update.company-information.service.gov.uk/company/17274007)).

Every state-level table includes **US Census 2-digit FIPS codes (`state_fips`)**, **ISO 3166-2 codes (`iso_3166_2`)**, and **US Census Regions & Divisions** for zero-friction econometric and geospatial joins with BLS, Census, ACS, NAIC, and FRED datasets. All 5 tables enforce **100% CSV ↔ JSON column and cell parity**, verified by our automated audit suite ([`scripts/validate_datasets.py`](scripts/validate_datasets.py)) and cryptographic manifest ([`CHECKSUMS.sha256`](CHECKSUMS.sha256)).

> **Canonical Reference & Interactive Calculators:** [https://compbond.com](https://compbond.com)  
> **2026 50-State Cost Index Study:** [https://compbond.com/reports/2026-us-workers-comp-surety-index](https://compbond.com/reports/2026-us-workers-comp-surety-index)  
> **Variable Dictionary:** [`CODEBOOK.md`](CODEBOOK.md) · **Data Descriptor:** [`METHODOLOGY.md`](METHODOLOGY.md) · **Version History:** [`CHANGELOG.md`](CHANGELOG.md)

---

## Dataset Inventory (`v2026.12.1` · Verified `2026-12-01`)

| # | Dataset | Rows | Columns | Epistemic Provenance | CSV | JSON | JSON Schema |
| --- | --- | ---: | ---: | --- | --- | --- | --- |
| 1 | **50 Core Workers' Comp Class Codes** (`class-codes-2026`) | 50 | 17 | `public_benchmark_range` | [`CSV`](data/class-codes-2026.csv) | [`JSON`](data/class-codes-2026.json) | [`Schema`](schemas/class-codes-2026.schema.json) |
| 2 | **50-State WC Bureaus, Statutes & Ghost Policies** (`state-wc-2026`) | 50 | 25 | `statutory_exact` + `composite_public_benchmark` | [`CSV`](data/state-wc-2026.csv) | [`JSON`](data/state-wc-2026.json) | [`Schema`](schemas/state-wc-2026.schema.json) |
| 3 | **50-State Surety Bond Statutory Limits & Forms** (`state-bonds-2026`) | 50 | 29 | `statutory_exact` | [`CSV`](data/state-bonds-2026.csv) | [`JSON`](data/state-bonds-2026.json) | [`Schema`](schemas/state-bonds-2026.schema.json) |
| 4 | **50-State Active 2026 TTD/PPD Caps & PPD Weeks** (`state-settlement-2026`) | 50 | 33 | `statutory_exact` | [`CSV`](data/state-settlement-2026.csv) | [`JSON`](data/state-settlement-2026.json) | [`Schema`](schemas/state-settlement-2026.schema.json) |
| 5 | **US Federal & UK Statutory Thresholds** (`federal-and-intl-statutes-2026`) | 9 | 15 | `statutory_exact` | [`CSV`](data/federal-and-intl-statutes-2026.csv) | [`JSON`](data/federal-and-intl-statutes-2026.json) | [`Schema`](schemas/federal-and-intl-statutes-2026.schema.json) |
| 6 | **50-State Official BLS QCEW SAWW & TTD Adequacy** (`bls-saww-2026`) | 50 | 19 | `bls_official_qcew` (Live Sync) | [`CSV`](data/bls-saww-2026.csv) | [`JSON`](data/bls-saww-2026.json) | [`Schema`](schemas/bls-saww-2026.schema.json) |

All 12 data files are cryptographically fingerprinted in [`CHECKSUMS.sha256`](CHECKSUMS.sha256) and described in [`datapackage.json`](datapackage.json). Live mirrored feeds and real-time `.gov` API proxies (`/api/live/federal-pulse`, `/api/live/fmcsa-bond`, `/api/live/tx-wc-employer`, `/api/live/wa-contractor-bond`) are served at `https://compbond.com/data/`.

---

## Reproducible 2026 Headline Statistics

All figures below are computed directly from `data/*.csv` via [`python3 examples/analyze_2026_benchmarks.py`](examples/analyze_2026_benchmarks.py):

- **50-State Statutory Max Weekly TTD Benefit Ceiling**:
  - Spread: **`3.71x`** — **`$655/wk`** (Mississippi) to **`$2,431/wk`** (Iowa, eff. Jul 1, 2026)
  - 50-State Median: **`$1,305/wk`** | Mean: **`$1,392.1/wk`**
  - Top 5 States: **IA `$2,431`**, **NH `$2,323`**, **WA `$2,303`** (`$9,981/mo ÷ 4.3333`), **IL `$2,046`**, **MA `$2,007`**
  - Bottom 5 States: **MS `$655`**, **GA `$800`**, **IN `$878`**, **LA `$903`**, **KS `$905`**
  - Mean TTD by US Census Region: **Northeast `$1,683`**, **West `$1,433`**, **Midwest `$1,412`**, **South `$1,181`**
- **50-State Statutory Max Weekly PPD Benefit Ceiling**:
  - Median: **`$1,116/wk`** | Mean: **`$1,103.5/wk`** | Range: **`$180/wk`** (RI specific-loss add-on) / **`$220/wk`** (AL) / **`$290/wk`** (CA) to **`$2,323/wk`** (NH)
- **50-State Workers' Comp Governance & Cost Index**:
  - Bureau Split: **35 NCCI** · **11 Independent Bureaus** (`CA, DE, IN, MA, MI, MN, NJ, NY, NC, PA, WI`) · **4 Monopolistic State Funds** (`ND, OH, WA, WY`)
  - Ghost Policy Status: **41 Allowed** · **3 Restricted** (`CA, NJ, NY`) · **4 Monopolistic Fund** · **2 Not Needed / Optional** (`SD, TX`)
  - Relative Cost Index Spread: **`2.18x`** — **`0.68x`** (Indiana) to **`1.48x`** (California); US median **`0.97x`**
- **50 Core Class Codes (`per $100 payroll`)**:
  - Median midpoint rate: **`$5.12`** | Mean: **`$5.81`** | Range: **`$0.22`** (`8803` CPA & Accounting) to **`$22.15`** (`5551` Roofing Contractors)
- **50-State Surety Bond Statutory Baselines**:
  - Auto Dealer Retail Baseline: **`$10,000`** (NJ) to **`$100,000`** (AZ, HI, NV); 50-state median **`$50,000`**
  - Contractor License Scope: **12 Statewide** · **28 Trade / Local** · **10 Threshold-Based** (baseline median **`$15,000`**)
  - Bonded Vehicle Title Multipliers: **28 at `1.5x`** · **9 at `2x`** · **1 at `1x`** (CA) · **12 Not Offered / Court Order**

---

## Quick Start (Python, R, DuckDB & Verification)

### Verify SHA-256 Checksums & Run Automated Audit Suite
```bash
shasum -a 256 -c CHECKSUMS.sha256       # macOS (use `sha256sum -c CHECKSUMS.sha256` on Linux)
python3 scripts/validate_datasets.py    # Schema, 1NF parity, FIPS integrity & invariants
python3 examples/analyze_2026_benchmarks.py
```

### Python (`pandas`) — Lossless Multi-Table Join via `state_fips`
```python
import pandas as pd

BASE = "https://raw.githubusercontent.com/Re-Min/compbond-open-data/main/data"
wc = pd.read_csv(f"{BASE}/state-wc-2026.csv", dtype={"state_fips": str})
settle = pd.read_csv(f"{BASE}/state-settlement-2026.csv", dtype={"state_fips": str})
bonds = pd.read_csv(f"{BASE}/state-bonds-2026.csv", dtype={"state_fips": str})

panel = (
    wc.merge(settle[["state_fips", "max_weekly_ttd_usd", "max_weekly_ppd_usd", "rate_effective_period"]], on="state_fips")
      .merge(bonds[["state_fips", "contractor_scope", "dealer_bond_baseline_usd"]], on="state_fips")
)
print(panel.groupby("census_region")[["rate_multiplier", "max_weekly_ttd_usd"]].mean().round(2))
```

### R (`readr` / `dplyr`)
```r
library(readr)
library(dplyr)

settle <- read_csv(
  "https://raw.githubusercontent.com/Re-Min/compbond-open-data/main/data/state-settlement-2026.csv",
  col_types = cols(state_fips = col_character())
)
settle |>
  group_by(census_region) |>
  summarise(median_ttd = median(max_weekly_ttd_usd), mean_ttd = mean(max_weekly_ttd_usd))
```

### DuckDB (Zero-Download SQL Query)
```sql
SELECT census_region, COUNT(*) AS states, ROUND(AVG(max_weekly_ttd_usd), 1) AS mean_ttd_usd
FROM read_csv_auto('https://raw.githubusercontent.com/Re-Min/compbond-open-data/main/data/state-settlement-2026.csv')
GROUP BY census_region
ORDER BY mean_ttd_usd DESC;
```

---

## FAIR Data Principles & Repository Layout

```text
compbond-open-data/
├── data/                                    # 5 canonical 1NF datasets (CSV + JSON pairs, 10 files)
├── schemas/                                 # 5 Draft 2020-12 JSON Schemas (additionalProperties: false)
├── scripts/validate_datasets.py             # Zero-dependency automated QA, parity & FIPS validator
├── examples/analyze_2026_benchmarks.py      # Reproducible descriptive statistics generator
├── docs/github-actions-validate.yml         # Ready-to-enable GitHub Actions CI workflow definition
├── CHECKSUMS.sha256                         # SHA-256 cryptographic manifest for all 10 data files
├── CODEBOOK.md                              # Complete variable dictionary & epistemic provenance tiers
├── METHODOLOGY.md                           # Formal Data Descriptor (sources, formulas, limitations)
├── CHANGELOG.md                             # Semantic version history & verified statutory updates
├── datapackage.json                         # Frictionless Data Package v2.0.0 with foreign keys
├── CITATION.cff                             # Machine-readable academic citation metadata
└── LICENSE                                  # Creative Commons Attribution 4.0 International (CC BY 4.0)
```

---

## Non-Copyright Compliance & Legal Disclaimer

CompBond **does not scrape, reproduce, or distribute copyrighted NCCI Holdings, Inc. proprietary manuals or subscriber-only loss-cost tables**. All class code pricing ranges are broad, publicly observable benchmark ranges compiled from public State Department of Insurance filings, Independent Rating Bureaus, and Monopolistic State Funds. Datasets are provided strictly for academic research, economic journalism, and educational benchmarking — not legal, tax, or actuarial advice. See [`METHODOLOGY.md`](METHODOLOGY.md) for full caveats and provenance notes.

---

## License & Citation

Published under [**Creative Commons Attribution 4.0 International (CC BY 4.0)**](LICENSE).

### BibTeX
```bibtex
@dataset{compbond_open_data_2026,
  author       = {Shuoyang and {CompBond Research Desk}},
  title        = {{CompBond 2026 US Workers' Compensation, Surety Bond \& Federal Statutory Open Datasets}},
  year         = {2026},
  month        = dec,
  version      = {2026.12.1},
  publisher    = {Prepflora Ltd (CompBond)},
  license      = {CC-BY-4.0},
  url          = {https://github.com/Re-Min/compbond-open-data}
}
```

### APA
> CompBond Research Desk (Prepflora Ltd). (2026). *CompBond 2026 US Workers' Compensation, Surety Bond & Federal Statutory Open Datasets* (Version 2026.12.1) [Data set]. GitHub. https://github.com/Re-Min/compbond-open-data (Canonical reference: https://compbond.com/methodology)

---

## Corrections & Contributions

Spotted a newly published state SAWW rate bulletin, statutory bond limit amendment, or agency form revision? Open a GitHub Issue with the official `.gov` / `.gov.uk` citation or submit via [compbond.com/contact](https://compbond.com/contact). Verified statutory corrections are audited and patched within **5 business days**.
