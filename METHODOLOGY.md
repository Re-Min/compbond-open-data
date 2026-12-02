# Data Descriptor & Compilation Methodology (`v2026.12.1`)

## 1. Background & Summary

Cross-state research on US commercial workers' compensation, occupational injury benefit adequacy, and commercial surety bonding is routinely impeded by extreme regulatory fragmentation. Unlike centralized federal insurance programs, US workers' compensation spans **50 separate state statutory regimes** divided across three distinct actuarial governance models — **35 NCCI jurisdictions**, **11 Independent Rating Bureaus**, and **4 Monopolistic State Funds** — while surety bond requirements are dispersed across more than 150 state contractor licensing boards, motor vehicle divisions, and secretary of state offices.

The **CompBond Open Data** release (`v2026.12.1`) provides a clean, relational, strictly **First Normal Form (`1NF`)** dataset covering all 50 US states, 50 core occupational classification benchmarks, and 9 core US federal and UK statutory programs. Every state-level table is standardized on **US Census 2-digit FIPS codes (`state_fips`)**, **ISO 3166-2 subdivision codes**, and **US Census Regions and Divisions** to support immediate econometric, legal, and actuarial joins with external microdata (e.g., BLS QCEW, Census CBP, ACS, NAIC Statutory Filings, and NASI annual reports).

---

## 2. Compilation Protocol & Primary Sources

Data are compiled and audited on a **semi-annual verification cycle** (aligned with the two dominant US statutory rate-reset dates: **January 1** and **July 1**, plus **October 1** fiscal resets in CT, RI, and TX).

### 2.1 Primary Statutory & Regulatory Sources
1. **State Workers' Compensation Weekly Benefit Bulletins (50 States)**: Official maximum TTD and PPD benefit rate tables published by state departments of labor, industrial commissions, and workers' compensation boards (e.g., California DIR/DWC, Texas TDI-DWC, Florida CFO/DWC, New York WCB, Illinois IWCC, Iowa DWC, Washington L&I, Wisconsin DWD).
2. **Rating Bureau & Monopolistic Fund Classifications**: Public classification schedules and rule summaries published by independent rating bureaus (CA WCIRB, NY NYCIRB, PA PCRB, DE DCRB, NJ NJCRIB, MA WCRIBMA, MN MWCIA, WI WCRB, MI CAOM, NC NCRB, IN ICRB) and monopolistic state funds (Ohio BWC, Washington L&I, North Dakota WSI, Wyoming DWS).
3. **State Surety Bond Statutes & Agency Forms**: State legislative codes and active licensing forms published by contractor licensing boards (e.g., CA CSLB, WA L&I, OR CCB, AZ ROC, NV NSCB, MD MHIC), motor vehicle divisions (DMV/BMV/MVD/MVA), and Secretaries of State.
4. **Federal & UK Statutes**:
   - U.S. Department of Labor (EBSA): ERISA Section 412 (`29 U.S.C. § 1112`; `29 CFR § 2580.412`).
   - Federal Motor Carrier Safety Administration (FMCSA): `49 U.S.C. § 13906`; `49 CFR § 387.307`.
   - U.S. General Services Administration / FAR: Federal Miller Act (`40 U.S.C. §§ 3131–3134`; `FAR 28.102`).
   - U.S. Customs and Border Protection (CBP): `19 U.S.C. § 1623`; `19 CFR Part 113`; CBP Directive `3510-004`.
   - Internal Revenue Service (IRS): `26 U.S.C. § 104(a)(1)` (Publication 525).
   - Centers for Medicare & Medicaid Services (CMS): `42 U.S.C. § 1395y(b)(2)` (WCMSA Reference Guide).
   - UK Health and Safety Executive (HSE): Employers' Liability (Compulsory Insurance) Act 1969 (`SI 1998/2573`, HSE40).

### 2.2 Non-Copyright Compliance Statement
CompBond **does not scrape, reproduce, or redistribute copyrighted proprietary manuals, loss-cost tables, or subscriber-only underwriting guides** published by NCCI Holdings, Inc. or private insurers. All `class-codes-2026` pricing metrics are broad, publicly observable US benchmark intervals derived from public state Department of Insurance (DOI) filings, independent bureau publications, and state funds, explicitly tagged with `provenance_tier = "public_benchmark_range"`.

---

## 3. Normalization Formulas & Coding Rules

### 3.1 Monthly-to-Weekly Statutory Cap Conversion (`state-settlement-2026`)
Three US jurisdictions publish statutory disability maximums on a **monthly** rather than weekly basis:
- **Arizona (`A.R.S. § 23-1041(E)`)**: 2026 Maximum Average Monthly Wage = `$6,131.00/mo`; at `66.67%` wage replacement, max monthly TTD = `$4,087.33/mo`.
- **Washington (`RCW 51.32.060`)**: Effective July 1, 2026 (120% of state average monthly wage), max monthly TTD = `$9,981.00/mo`.
- **Wyoming (`Wyo. Stat. § 27-14-403`)**: Monthly statewide average wage cap indexed quarterly by Wyoming DWS.

To allow uniform 50-state weekly comparisons, monthly ceilings are normalized using the standard actuarial conversion factor of **4.3333 weeks per month** (`52 ÷ 12`) and rounded to the nearest integer USD:

$$\text{Weekly Equivalent (USD)} = \operatorname{round}\!\left(\frac{\text{Monthly Statutory Max}}{52 / 12}\right)$$

Example (Arizona 2026): $\$4{,}087.33 \div 4.3333 = \$943.24 \rightarrow \$943/\text{wk}$.  
Example (Washington Jul 2026): $\$9{,}981.00 \div 4.3333 = \$2{,}303.32 \rightarrow \$2{,}303/\text{wk}$.

### 3.2 Derived Scheduled Extremity Ceilings (`state-settlement-2026`)
Three derived numeric columns (`arm_scheduled_max_usd`, `leg_scheduled_max_usd`, `hand_scheduled_max_usd`) are calculated deterministically as:

$$\text{Scheduled Max (USD)} = \text{Statutory Weeks} \times \text{max\_weekly\_ppd\_usd}$$

These represent **unadjusted scheduled indemnity ceilings** for 100% total anatomical loss of the specified member. They exclude medical benefits, vocational rehabilitation, disfigurement awards, lifetime total-disability pensions, and unscheduled body-as-a-whole / spine / head impairment valuations.

### 3.3 Surety Bond Baseline Extraction (`state-bonds-2026`)
Where a state mandates tiered bond penalties by contractor revenue, license class, or dealership sales volume (e.g., AZ ROC `$9,000–$100,000`, NV NSCB `$1,000–$500,000`, MD MVA `$15,000–$300,000`), `*_bond_amount` preserves the complete statutory range description while `*_bond_baseline_usd` records the **primary entry-tier retail/residential statutory requirement** for standardized quantitative analysis.

### 3.4 Relative Workers' Comp Cost Index (`state-wc-2026`)
`rate_multiplier` is a dimensionless composite index normalized around `1.00` (50-state median = `0.97`, range `0.68` in Indiana to `1.48` in California). It captures relative cross-state loss-cost dispersion from public DOI rate filings and state-fund rate books. It is **not** an individual carrier Loss Cost Multiplier (LCM) and cannot substitute for an insurer's binding rate filing.

---

## 4. Technical Validation & Quality Assurance

Every release is audited via our zero-dependency validation suite (`scripts/validate_datasets.py`; CI workflow template provided in `docs/github-actions-validate.yml`):

1. **JSON Schema Draft 2020-12 Validation**: Every dataset JSON file is validated against `schemas/*.schema.json` with `additionalProperties: false`, regex format constraints (`state_fips`, `iso_3166_2`, ISO dates, `https://` URLs), enum verification, and numeric bounds.
2. **100% 1NF CSV ↔ JSON Parity**: Verifies identical column names, identical column order, identical row counts, and exact numeric/string cell equivalence across all 5 CSV/JSON pairs.
3. **50-State Referential Integrity**: Confirms exact 1:1 presence of all 50 US states, unique zero-padded 2-digit FIPS codes (`01`–`56`), matching ISO 3166-2 identifiers, and identical Census Region/Division mappings across all three state tables.
4. **Actuarial & Statutory Invariants**: Confirms `rate_low <= benchmark_mid <= rate_high`, exact `35 NCCI / 11 Independent / 4 Monopolistic` bureau counts, `max_weekly_ppd_usd <= max_weekly_ttd_usd`, and exact deterministic derivation of `arm/leg/hand_scheduled_max_usd`.
5. **Cryptographic Digest Verification**: Validates SHA-256 checksums for all 10 data files against `CHECKSUMS.sha256`.
6. **Frictionless Data Package Sync**: Confirms every resource and field listed in `datapackage.json` matches the live CSV headers verbatim.

---

## 5. Limitations & Measurement Caveats

1. **PPD Structural Heterogeneity**: Comparing `max_weekly_ppd_usd` across states requires accounting for statutory regime differences. For example, **Wisconsin** pairs a low weekly PPD ceiling (`$454/wk`) with a 500-week arm schedule (`$227,000`), **Pennsylvania** pairs 410 arm weeks with full TTD-tier weekly rates (`$1,394/wk` = `$571,540`), **California** caps standard PD at `$290/wk` while awarding lifetime pensions for PD ≥ 70%, and **Rhode Island**'s `$180/wk` specific-loss rate is paid *in addition to* ongoing weekly indemnity.
2. **Spendable vs. Gross Wage Replacement**: Most states calculate TTD at `66.67%` of gross Average Weekly Wage, whereas **Alaska, Connecticut, Iowa, Michigan, New Hampshire, and Rhode Island** calculate benefits as `75%` or `80%` of spendable (after-tax) earnings, subject to marital/dependency tax tables.
3. **Washington Per-Hour Rating**: Washington L&I assesses workers' compensation premiums per **worker-hour** rather than per `$100` of payroll; `rate_multiplier` represents an annualized relative cost index for cross-state comparison only.
4. **Municipal Overrides**: In the 28 states coded `Trade / Local` under `contractor_scope`, cities and counties (e.g., Chicago, Houston, Dallas, Columbus, Denver, NYC) impose independent local license and permit bond limits that vary by municipality.
5. **No Legal, Tax, or Actuarial Advice**: Datasets are published for academic research, economic journalism, and educational benchmarking under CC BY 4.0. Always confirm binding obligations against current state statutes and licensed professionals.

---

## 6. Maintenance & Public Corrections SLA

CompBond audits all 5 datasets twice annually (following January 1 and July 1 statutory rate resets) and investigates documented corrections submitted via [GitHub Issues](https://github.com/Re-Min/compbond-open-data/issues) or [compbond.com/contact](https://compbond.com/contact) within **5 business days**. Every substantive revision increments the semantic release version (`YYYY.MM.patch`) and is logged in [`CHANGELOG.md`](CHANGELOG.md).
