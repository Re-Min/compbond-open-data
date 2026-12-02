# Changelog

All notable factual corrections, statutory updates, and schema changes to **CompBond Open Data** are documented in this file. Release identifiers follow Calendar + Patch versioning (`vYYYY.MM.patch`).

---

## [v2026.12.1] — 2026-12-01 (Academic & Schema v2.0.0 Release)

### Statutory Fact-Check & 50-State Data Corrections (`state-settlement-2026`)
Completed a full 50-state verification audit against active 2026 state labor department rate bulletins as of `2026-12-01`:
- **Arizona (`AZ`)**: Corrected 2026 max weekly TTD/PPD equivalent from `$1,218` to **`$943/wk`** (verified against ICA 2026 Max Average Monthly Wage `$6,131/mo` × `66.67%` = `$4,087.33/mo` ÷ `4.3333`).
- **Maine (`ME`)**: Updated effective July 1, 2026 (125% SAWW) max weekly TTD/PPD from `$1,185` to **`$1,561/wk`** (`$1,561.40`).
- **Iowa (`IA`)**: Updated effective July 1, 2026 max weekly TTD to **`$2,431/wk`** and PPD to **`$2,237/wk`** (highest statutory TTD ceiling nationally).
- **New Hampshire (`NH`)**: Updated effective July 1, 2026 (150% SAWW) max weekly TTD/PPD to **`$2,323/wk`**.
- **Washington (`WA`)**: Updated effective July 1, 2026 (120% SAMW, `$9,981/mo`) to **`$2,303/wk`** equivalent.
- **California (`CA`)**: Updated 2026 max weekly TTD from `$1,680` to **`$1,764/wk`** (`$1,764.11` eff. Jan 1, 2026; standard PD cap remains `$290/wk`).
- **Texas (`TX`)**: Updated FY 2027 (eff. Oct 1, 2026) max weekly TTD from `$1,231` to **`$1,314/wk`** and PPD/IIBs from `$862` to **`$920/wk`**.
- **Florida (`FL`)**: Updated 2026 max weekly TTD from `$1,295` to **`$1,358/wk`** and Impairment Income Benefits (75% TTD) from `$971` to **`$1,019/wk`**.
- **New York (`NY`)**: Updated effective July 1, 2026 max weekly TTD/PPD from `$1,218` to **`$1,282/wk`** (`$1,281.50`).
- **Illinois (`IL`)**: Updated effective July 15, 2026 max weekly TTD to **`$2,046/wk`** (`$2,045.63`).
- **Massachusetts (`MA`)**: Updated effective Oct 1, 2026 max weekly TTD to **`$2,007/wk`** (`$2,007.20`).
- **Wisconsin (`WI`)**: Updated statutory PPD cap effective Apr 1, 2026 under 2025 Wis. Act 145 from `$438` to **`$454/wk`** (TTD `$1,375/wk`).
- **Mississippi (`MS`)**: Updated 2026 max weekly TTD/PPD to **`$655/wk`** (`$654.63`, lowest statutory TTD ceiling nationally; 50-state spread updated from `3.5x` to **`3.71x`**; 50-state median TTD updated from `$1,223` to **`$1,305/wk`**).
- Updated remaining active 2026 statutory rate windows across all 50 states and added `rate_effective_period` to every record.

### Added (Schema `2.0.0` & Academic Infrastructure)
- **New 5th Normalized Dataset**: `data/federal-and-intl-statutes-2026.{csv,json}` (9 records covering ERISA § 412 standard & employer securities, FMCSA BMC-84 & BMC-85, Federal Miller Act, US CBP Activity Code 1 Continuous Bond, IRC § 104(a)(1), CMS WCMSA thresholds, and UK Employers' Liability Act 1969).
- **Standard Academic Geographic Keys**: Added US Census 2-digit `state_fips` (`01`–`56`), `iso_3166_2` (`US-AL`–`US-WY`), `census_region`, and `census_division` to all three 50-state tables.
- **Primary Statutory & Regulatory Provenance**: Joined `wc_statute`, `official_form_code`, `uninsured_penalty`, `verification_portal`, `contractor_statute`, `dealer_statute`, `dealer_bond_form`, `bonded_title_statute`, `bonded_title_forms`, `bonded_title_duration`, `notice_deadline`, `filing_limitation`, `attorney_fee_cap`, `provenance_tier`, and `last_verified_iso` directly into the exported tables.
- **Formal Validation & Documentation Suite**:
  - `schemas/*.schema.json` (5 JSON Schema Draft 2020-12 files with `additionalProperties: false`).
  - `CODEBOOK.md` (complete variable dictionary across all 5 tables).
  - `METHODOLOGY.md` (*Nature Scientific Data*-style Data Descriptor).
  - `CHECKSUMS.sha256` (cryptographic SHA-256 manifest for all 10 data files).
  - `scripts/validate_datasets.py` (zero-dependency automated audit suite).
  - `examples/analyze_2026_benchmarks.py` (reproducible econometric summary generator).
  - `docs/github-actions-validate.yml` (ready-to-enable GitHub Actions CI workflow running schema, parity, integrity, and checksum verification).

### Changed (Breaking Schema Normalization)
- **100% 1NF CSV ↔ JSON Parity**: Standardized JSON `records` from legacy TypeScript `camelCase` keys to canonical `snake_case` keys matching CSV column names, order, and atomic scalar values 1:1.
- **Scholarly Prose Hygiene**: Removed informal exclamation marks from structured text fields across all exported datasets.
- Updated `datapackage.json` to Frictionless Data Package v2.0.0 covering all 5 tables with explicit primary and foreign keys.

---

## [v2026.12.0] — 2026-12-01 (Initial Public Release)
- Initial public CC BY 4.0 release of 4 tables (`class-codes-2026`, `state-wc-2026`, `state-bonds-2026`, `state-settlement-2026`), `datapackage.json`, `CITATION.cff`, and `LICENSE`.
