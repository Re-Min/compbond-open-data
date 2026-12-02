# Variable Codebook — CompBond US Workers' Compensation & Surety Bond Open Datasets (`v2026.12.1`)

- **Release Version**: `2026.12.1` (Schema `2.0.0`)
- **Verification Cutoff**: `2026-12-01`
- **Tabular Form**: Strict First Normal Form (`1NF`) — atomic scalar values (`string`, `integer`, `number`, `boolean`, `null`) with 100% column and value parity between `.csv` and `.json` files.
- **Cross-Table Join Keys**: All three 50-state tables share identical `state_code` (USPS 2-letter), `state_fips` (US Census 2-digit string, `"01"`–`"56"`), `iso_3166_2` (`"US-AL"`–`"US-WY"`), `slug`, `census_region`, and `census_division` columns for lossless relational joins with US Census, BLS, ACS, NAIC, and FRED data.

## Epistemic Provenance Taxonomy

Every table and analytic column is explicitly classified under one of three provenance tiers:

| Tier | Identifier | Definition |
| --- | --- | --- |
| **Statutory Exact** | `statutory_exact` | Directly prescribed by active federal code, state workers' compensation act, state motor vehicle/licensing statute, UK statutory instrument, or official `.gov` / `.gov.uk` rate bulletin. |
| **Public Benchmark Range** | `public_benchmark_range` | Publicly observable market or advisory rate interval compiled from state Department of Insurance (DOI) filings, independent rating bureaus, and monopolistic state funds. Not proprietary NCCI manual text. |
| **Composite Public Benchmark** | `composite_public_benchmark` | Normalized cross-state relative index (`1.00` ≈ US median) derived from public state loss-cost filings and state-fund rate schedules for comparative benchmarking only. |

---

## Table 1: `class-codes-2026.{csv,json}` (50 rows · 17 columns)

Core 4-digit US workers' compensation occupational classifications, public benchmark rate ranges per $100 of payroll, and multi-bureau code cross-references.

| Column | Type | Units / Format | Provenance Tier | Constraints / Coding Notes |
| --- | --- | --- | --- | --- |
| `code` | `string` | 4-digit code (`^[0-9]{4}$`) | Regulatory classification | Primary key; standard 4-digit NCCI-convention occupational code (e.g., `"8810"`, `"5551"`). |
| `title` | `string` | Plain text | Regulatory classification | Full occupational classification description (plain-English public summary, not verbatim copyrighted manual scope text). |
| `short_title` | `string` | Plain text | Derived label | Concise display label for tables and dashboards. |
| `category` | `string` | Enum (6 values) | Taxonomy | One of: `Office & Sales`, `Construction & Trades`, `Transportation & Logistics`, `Services & Hospitality`, `Retail & Wholesale`, `Healthcare & Professional`. |
| `risk_tier` | `string` | Enum (4 values) | Derived tier | Relative loss-cost severity tier: `Low`, `Moderate`, `High`, `Very High`. |
| `rate_low_per_100` | `number` | USD / $100 payroll | `public_benchmark_range` | Lower bound of observed public US benchmark rate interval (`> 0`). |
| `rate_high_per_100` | `number` | USD / $100 payroll | `public_benchmark_range` | Upper bound of observed public US benchmark rate interval (`>= benchmark_mid_per_100`). |
| `benchmark_mid_per_100` | `number` | USD / $100 payroll | `public_benchmark_range` | Representative US midpoint rate (`rate_low_per_100 <= mid <= rate_high_per_100`). |
| `ca_wcirb_code` | `string` | Bureau code string | Regulatory classification | Corresponding California WCIRB classification code (notes dual-wage splits where applicable, e.g. `"5552/5553"`). |
| `ny_nycirb_code` | `string` | Bureau code string | Regulatory classification | Corresponding New York NYCIRB classification code. |
| `pa_pcrb_code` | `string` | Bureau code string | Regulatory classification | Corresponding Pennsylvania PCRB numeric code (distinct numbering system, e.g., `"0953"` for clerical, `"0659"` for roofing). |
| `split_eligible` | `boolean` | `true` / `false` | Underwriting rule | Indicates whether payroll is generally eligible for standard-exception or interchange-of-labor payroll splitting when contemporaneous timecards are maintained. |
| `included_roles` | `string` | `; `-delimited list (1NF) | Descriptive scope | Representative job roles commonly assigned to this classification. |
| `audit_trap` | `string` | Plain text | Underwriting note | Primary payroll-audit reclassification hazard documented across public bureau audit rules. |
| `provenance_tier` | `string` | Const | Metadata | `"public_benchmark_range"` |
| `last_verified_iso` | `string` | ISO 8601 (`YYYY-MM-DD`) | Metadata | Date of most recent verification (`"2026-12-01"`). |
| `canonical_url` | `string` | HTTPS URL | Identifier | Persistent reference URL on `compbond.com`. |

---

## Table 2: `state-wc-2026.{csv,json}` (50 rows · 25 columns)

All 50 US states' workers' compensation rating bureau jurisdictions, statutory citations, relative public cost indices, coverage thresholds, ghost policy rules, exemption forms, and statutory uninsured penalties.

| Column | Type | Units / Format | Provenance Tier | Constraints / Coding Notes |
| --- | --- | --- | --- | --- |
| `state_code` | `string` | USPS 2-letter (`^[A-Z]{2}$`) | Geographic key | Primary key (`"AL"`–`"WY"`). |
| `state_fips` | `string` | 2-digit string (`^[0-9]{2}$`) | Geographic key | US Census Bureau 2-digit FIPS code (`"01"`–`"56"`, zero-padded). |
| `iso_3166_2` | `string` | `^US-[A-Z]{2}$` | Geographic key | ISO 3166-2 subdivision identifier (`"US-AL"`–`"US-WY"`). |
| `state_name` | `string` | Plain text | Geographic key | Full official US state name. |
| `slug` | `string` | Lowercase kebab-case | Geographic key | URL-safe canonical state identifier (e.g., `"new-york"`). |
| `census_region` | `string` | Enum (4 values) | Geographic taxonomy | US Census Bureau Region: `Northeast`, `Midwest`, `South`, `West`. |
| `census_division` | `string` | Enum (9 values) | Geographic taxonomy | US Census Bureau Division (`New England`, `Middle Atlantic`, `East North Central`, `West North Central`, `South Atlantic`, `East South Central`, `West South Central`, `Mountain`, `Pacific`). |
| `bureau_type` | `string` | Enum (3 values) | `statutory_exact` | Jurisdiction governance model: `NCCI` (35 states), `Independent Bureau` (11 states: CA, DE, IN, MA, MI, MN, NJ, NY, NC, PA, WI), or `Monopolistic State Fund` (4 states: ND, OH, WA, WY). |
| `bureau_name` | `string` | Plain text | `statutory_exact` | Official rating bureau or monopolistic fund administering loss costs/rates. |
| `state_agency` | `string` | Plain text | `statutory_exact` | Primary state workers' compensation regulatory agency. |
| `agency_url` | `string` | HTTPS URL | `statutory_exact` | Official `.gov` / agency portal URL. |
| `wc_statute` | `string` | Legal citation | `statutory_exact` | Primary statutory title/chapter enacting the state's Workers' Compensation Act. |
| `coverage_threshold` | `string` | Statutory rule text | `statutory_exact` | Employee headcount or payroll threshold triggering mandatory WC coverage (notes construction-specific 1-employee overrides and TX/SD voluntary frameworks). |
| `rate_multiplier` | `number` | Dimensionless index | `composite_public_benchmark` | Relative public cost index (`0.68` IN to `1.48` CA; median `0.97`; `1.00` ≈ US median baseline). |
| `ghost_policy_status` | `string` | Enum (4 values) | `statutory_exact` | Availability of minimum-premium zero-payroll policies for solo owners: `Allowed` (41), `Restricted` (3: CA, NJ, NY), `Monopolistic Fund` (4: ND, OH, WA, WY), `Not Needed / Optional` (2: SD, TX). |
| `ghost_policy_cost_range` | `string` | USD/yr text range | `composite_public_benchmark` | Publicly observed annual minimum-premium range (or `"N/A — Must use ..."` for monopolistic funds). |
| `exemption_rule` | `string` | Statutory summary | `statutory_exact` | Statutory rules governing sole proprietor, LLC member, and corporate officer opt-outs. |
| `official_form_code` | `string` | Agency form ID | `statutory_exact` | Official state agency exemption, waiver, or officer exclusion form code (e.g., NY `Form CE-200`, PA `Form LIBC-509`, OK `CC-Form-36A`). |
| `exemption_fee_note` | `string` | Statutory fee/cycle | `statutory_exact` | State statutory filing fee and renewal interval for exemption certificates. |
| `uninsured_penalty` | `string` | Statutory penalty text | `statutory_exact` | Civil fines, stop-work authority, and criminal penalties for operating without mandatory WC coverage. |
| `verification_portal` | `string` | Agency tool name | `statutory_exact` | Official public Proof of Coverage (POC) or exemption lookup registry. |
| `rate_index_provenance` | `string` | Const | Metadata | `"composite_public_benchmark"` (applies to `rate_multiplier` and `ghost_policy_cost_range`). |
| `statutory_provenance` | `string` | Const | Metadata | `"statutory_exact"` (applies to bureau, statute, threshold, forms, and penalties). |
| `last_verified_iso` | `string` | ISO 8601 (`YYYY-MM-DD`) | Metadata | Date of most recent audit (`"2026-12-01"`). |
| `canonical_url` | `string` | HTTPS URL | Identifier | Persistent state reference URL on `compbond.com`. |

---

## Table 3: `state-bonds-2026.{csv,json}` (50 rows · 29 columns)

50-state statutory commercial surety bond limits, primary enabling statutes, official licensing/DMV bond form numbers, bonded vehicle title multipliers/retention periods, and notary bond terms.

| Column | Type | Units / Format | Provenance Tier | Constraints / Coding Notes |
| --- | --- | --- | --- | --- |
| `state_code`, `state_fips`, `iso_3166_2`, `state_name`, `slug`, `census_region`, `census_division` | `string` | Standard geo keys | Geographic key | Exact 1:1 foreign-key alignment with `state-wc-2026`. |
| `contractor_scope` | `string` | Enum (3 values) | `statutory_exact` | Regulatory tier: `Statewide` (12 states), `Trade / Local` (28 states), `Threshold-Based` (10 states — triggered by credit score, net-worth deficit, non-resident status, or contract size). |
| `contractor_statute` | `string` | Legal citation | `statutory_exact` | Primary state statutory citation governing contractor licensing or trade bonds. |
| `contractor_bond_amount` | `string` | Descriptive statutory tier | `statutory_exact` | Full statutory tier schedule (e.g., CA `$25,000` SB 607; WA `$30,000 General / $15,000 Specialty` SB 5368; AZ `$9,000 – $100,000` volume-tiered). |
| `contractor_bond_baseline_usd` | `integer` | USD | `statutory_exact` | Primary entry-tier residential/retail or representative municipal baseline statutory bond penalty in USD (used for standardized cross-state quantitative comparisons; consult `contractor_bond_amount` for tiered schedules). |
| `contractor_board` | `string` | Plain text | `statutory_exact` | State contractor licensing board or primary local regulatory body. |
| `contractor_board_url` | `string` | HTTPS URL | `statutory_exact` | Official licensing board or municipal portal URL. |
| `dealer_statute` | `string` | Legal citation | `statutory_exact` | Primary state motor vehicle dealer bonding statute. |
| `dealer_bond_form` | `string` | Agency form ID | `statutory_exact` | Official DMV or motor vehicle commission dealer bond form code (e.g., CA `Form OL 25`, AZ `ADOT Form 48-6102`, AL `ALDOR Form MVT 4-3`). |
| `dealer_bond_amount` | `string` | Descriptive statutory tier | `statutory_exact` | Statutory motor vehicle dealer surety bond amounts across retail, used, wholesale, and motorcycle tiers. |
| `dealer_bond_baseline_usd` | `integer` | USD | `statutory_exact` | Primary retail/independent motor vehicle dealer statutory bond amount in USD (`$10,000` NJ to `$100,000` AZ/HI/NV; median `$50,000`). |
| `dealer_agency` | `string` | Plain text | `statutory_exact` | State DMV, Secretary of State, or Motor Vehicle Commission administering dealer licenses. |
| `bonded_title_statute` | `string` | Legal citation | `statutory_exact` | Primary certificate-of-title indemnity bond statute (or court-order title statute where bonded titles are not offered). |
| `bonded_title_forms` | `string` | Agency form IDs | `statutory_exact` | Official DMV title bond application, VIN verification, and surety bond form numbers. |
| `bonded_title_multiplier` | `string` | Enum (4 values) | `statutory_exact` | Required surety penalty multiple of appraised/NADA/SPV vehicle value: `1x (Fair Market Value)` (1: CA), `1.5x` (28), `2x` (9), or `Not Offered / Court Order` (12). |
| `bonded_title_duration` | `string` | Retention window | `statutory_exact` | Statutory duration the surety bond remains active on file (typically 3 years; 4–5 years in select states such as WI). |
| `notary_bond_amount` | `string` | USD or `"Not required"` | `statutory_exact` | Statutory notary public surety bond penalty (e.g., `$50,000` AL, `$25,000` IN/MT, `$15,000` CA/NE, or `"Not required"`). |
| `notary_term` | `string` | Commission term | `statutory_exact` | Statutory notary commission validity period (2 to 10 years, or lifetime in LA with 5-year bond renewal). |
| `provenance_tier` | `string` | Const | Metadata | `"statutory_exact"` |
| `last_verified_iso` | `string` | ISO 8601 (`YYYY-MM-DD`) | Metadata | `"2026-12-01"` |
| `contractor_url`, `auto_dealer_url`, `bonded_title_url` | `string` | HTTPS URLs | Identifiers | Canonical state-level bond reference URLs on `compbond.com`. |

---

## Table 4: `state-settlement-2026.{csv,json}` (50 rows · 33 columns)

Active 2026 statutory workers' compensation weekly TTD and PPD benefit ceilings, wage replacement percentages, waiting periods, scheduled loss-of-use body-part weeks, derived scheduled maximums, statutory notice/filing deadlines, and attorney fee caps across all 50 states.

| Column | Type | Units / Format | Provenance Tier | Constraints / Coding Notes |
| --- | --- | --- | --- | --- |
| `state_code`, `state_fips`, `iso_3166_2`, `state_name`, `slug`, `census_region`, `census_division` | `string` | Standard geo keys | Geographic key | Exact 1:1 foreign-key alignment with `state-wc-2026`. |
| `wc_statute` | `string` | Legal citation | `statutory_exact` | Primary Workers' Compensation Act statutory citation. |
| `rate_effective_period` | `string` | Date window text | `statutory_exact` | Official statutory rate bulletin effective window active on `2026-12-01` (e.g., `"2026-07-01 to 2027-06-30"`, `"2026-01-01 to 2026-12-31"`, `"2026-10-01 to 2027-09-30"`, or `"Statutory Fixed"` for legislative fixed-cap states such as GA/MS/IN). |
| `wage_replacement_rate` | `number` | Decimal ratio (`0.50`–`0.90`) | `statutory_exact` | Statutory base wage replacement ratio applied to Average Weekly Wage (`0.6667` = 66.67% gross in most states; `0.75` or `0.80` spendable/after-tax in AK, CT, IA, MI, NH, RI). |
| `max_weekly_ttd_usd` | `integer` | USD / week | `statutory_exact` | Official active 2026 statutory maximum weekly Temporary Total Disability benefit, rounded to nearest whole dollar. Monthly-statute states (**AZ** `$4,087.33/mo`, **WA** `$9,981/mo`, **WY** monthly SAWW) are normalized to weekly equivalents via `monthly ÷ 4.3333`. |
| `max_weekly_ppd_usd` | `integer` | USD / week | `statutory_exact` | Official active 2026 statutory maximum weekly Permanent Partial Disability benefit (USD/week). Note structural statutory variations: fixed-cap scheduled PPD states (e.g., **AL** `$220`, **CA** `$290`, **OK** `$375`, **WI** `$454`, **CO** `$459`) and specific-loss add-on schedules (**RI** `$180/wk` paid in addition to ongoing indemnity under R.I. Gen. Laws § 28-33-19). |
| `waiting_period_days` | `integer` | Calendar days (`1`–`14`) | `statutory_exact` | Statutory initial disability waiting period before indemnity accrues (typically 3 or 7 days; retroactive payment rules apply after extended disability). |
| `arm_weeks`, `leg_weeks`, `hand_weeks`, `foot_weeks`, `eye_weeks`, `thumb_weeks`, `index_finger_weeks`, `hearing_both_ears_weeks` | `integer` | Statutory weeks | `statutory_exact` | Scheduled Loss of Use (SLU) full-loss week allocations for 8 canonical anatomical regions. For pure AMA Whole Person Impairment states (e.g., AK, CA, FL, KY, MN, TX), represents standard equivalent weeks for cross-state comparative modeling; consult `impairment_system` before legal application. |
| `arm_scheduled_max_usd`, `leg_scheduled_max_usd`, `hand_scheduled_max_usd` | `integer` | USD (derived) | Derived statutory ceiling | Exact product `body_part_weeks × max_weekly_ppd_usd`. Represents statutory unadjusted scheduled indemnity ceiling for 100% loss of the respective extremity (excludes medical care, vocational benefits, disfigurement, and unscheduled body-as-a-whole claims). |
| `impairment_system` | `string` | Enum (3 values) | `statutory_exact` | Dominant permanent impairment valuation framework: `Scheduled Loss of Use`, `AMA Whole Person Impairment`, or `Hybrid Statutory Schedule`. |
| `notice_deadline` | `string` | Statutory deadline | `statutory_exact` | Statutory time limit for injured worker to notify employer of work injury (ranges from 72 hours in WY to 90–120 days). |
| `filing_limitation` | `string` | Statute of limitations | `statutory_exact` | Formal administrative claim-filing statute of limitations (ranges from 6 months in WV to 6 years in WI). |
| `attorney_fee_cap` | `string` | Statutory cap text | `statutory_exact` | Statutory claimant attorney contingency fee limit or judicial approval standard. |
| `agency_name` | `string` | Plain text | `statutory_exact` | State workers' compensation board, commission, or labor division publishing the rate bulletin. |
| `agency_url` | `string` | HTTPS URL | `statutory_exact` | Official `.gov` agency URL. |
| `provenance_tier` | `string` | Const | Metadata | `"statutory_exact"` |
| `last_verified_iso` | `string` | ISO 8601 (`YYYY-MM-DD`) | Metadata | `"2026-12-01"` |
| `canonical_url` | `string` | HTTPS URL | Identifier | Persistent state settlement chart URL on `compbond.com`. |

---

## Table 5: `federal-and-intl-statutes-2026.{csv,json}` (9 rows · 15 columns)

Normalized table of US federal statutory surety bond, federal workers' compensation tax exclusion, Medicare Secondary Payer (WCMSA) review thresholds, and UK compulsory Employers' Liability statutory requirements.

| Column | Type | Units / Format | Provenance Tier | Constraints / Coding Notes |
| --- | --- | --- | --- | --- |
| `statute_id` | `string` | Kebab-case slug | Primary key | Unique persistent identifier (e.g., `"us-erisa-412-standard"`, `"us-fmcsa-bmc-84"`, `"uk-elci-act-1969"`). |
| `jurisdiction` | `string` | Enum (2 values) | Geographic key | `"US Federal"` or `"United Kingdom"`. |
| `iso_3166_1` | `string` | Enum (`US`, `GB`) | Geographic key | ISO 3166-1 alpha-2 country code. |
| `domain` | `string` | Plain text | Taxonomy | Regulatory domain (e.g., `Retirement Fiduciary Bond`, `Freight Broker Financial Security`, `Public Works Contract Bond`, `Customs Import Bond`, `Workers' Comp Tax Exclusion`, `Medicare Secondary Payer`, `Compulsory Employers' Liability`). |
| `program_name` | `string` | Plain text | `statutory_exact` | Formal statutory program or regulatory mandate name. |
| `primary_citation` | `string` | Legal citation | `statutory_exact` | Exact U.S.C., C.F.R., I.R.C., FAR, CBP Directive, or UK Act / Statutory Instrument citation. |
| `administering_agency` | `string` | Plain text | `statutory_exact` | Federal or UK administering agency (DOL EBSA, FMCSA, GSA, CBP, IRS, CMS, UK HSE). |
| `official_agency_url` | `string` | HTTPS URL | `statutory_exact` | Official `.gov` or `.gov.uk` guidance URL. |
| `currency` | `string` | ISO 4217 (`USD`, `GBP`) | Units | Denominated statutory currency. |
| `statutory_floor_amount` | `integer` | Currency units | `statutory_exact` | Statutory minimum bond penalty, contract threshold, or coverage floor (`0` for non-threshold tax exclusion). |
| `statutory_ceiling_amount` | `integer \| null` | Currency units | `statutory_exact` | Statutory maximum cap (`null` / empty in CSV where statute imposes no upper dollar cap, e.g., Federal Miller Act, CBP Continuous Bond, UK EL minimum). |
| `formula_or_threshold_rule` | `string` | Statutory formula text | `statutory_exact` | Concise exact statutory calculation rule, rounding step, or penalty schedule. |
| `provenance_tier` | `string` | Const | Metadata | `"statutory_exact"` |
| `last_verified_iso` | `string` | ISO 8601 (`YYYY-MM-DD`) | Metadata | `"2026-12-01"` |
| `canonical_url` | `string` | HTTPS URL | Identifier | Persistent reference URL on `compbond.com`. |

---

## Table 6: `bls-saww-2026.{csv,json}` (50 rows · 19 columns)

Quarterly synced U.S. Bureau of Labor Statistics (BLS) QCEW Total Covered Employment (Industry 10, NAICS All-Industries) average weekly wages joined by 2-digit US Census FIPS against CompBond's active 2026 statutory TTD caps.

| Column | Type | Units / Format | Provenance Tier | Constraints / Coding Notes |
| --- | --- | --- | --- | --- |
| `state_code`, `state_fips`, `iso_3166_2`, `state_name`, `slug`, `census_region`, `census_division` | `string` | Standard geo keys | Geographic key | Exact 1:1 foreign-key alignment with `state-wc-2026`. |
| `bls_period` | `string` | `YYYY Q#` | `bls_official_qcew` | Latest published BLS QCEW quarter (e.g., `"2026 Q1"`). |
| `bls_avg_weekly_wage_usd` | `integer` | USD / week | `bls_official_qcew` | Official BLS QCEW quarterly average weekly wage (`own_code=0`, `industry_code=10`, `agglvl_code=50`). |
| `bls_yoy_wage_change_usd` | `integer` | USD / week | `bls_official_qcew` | Over-the-year dollar change in average weekly wage (`oty_avg_wkly_wage_chg`). |
| `bls_yoy_wage_change_pct` | `number` | Percent (`%`) | `bls_official_qcew` | Over-the-year percentage change in average weekly wage (`oty_avg_wkly_wage_pct_chg`). |
| `bls_covered_employment` | `integer` | Workers | `bls_official_qcew` | Month-3 UI-covered total employment (`month3_emplvl`). |
| `bls_establishments` | `integer` | Count | `bls_official_qcew` | Quarterly UI-covered business establishments (`qtrly_estabs`). |
| `statutory_max_ttd_usd` | `integer` | USD / week | `statutory_exact` | Exact active 2026 statutory max weekly TTD joined from `state-settlement-2026`. |
| `ttd_cap_to_bls_saww_pct` | `number` | Percent (`%`) | Derived ratio | Exact ratio `round((statutory_max_ttd_usd / bls_avg_weekly_wage_usd) * 100, 1)`, measuring statutory benefit ceiling adequacy against actual local wages. |
| `provenance_tier` | `string` | Const | Metadata | `"bls_official_qcew"` |
| `synced_at_iso` | `string` | ISO 8601 (`YYYY-MM-DD`) | Metadata | Date synced from BLS QCEW Open Data API. |
| `source_api_url` | `string` | HTTPS URL | Provenance | Exact BLS QCEW CSV slice URL (`https://data.bls.gov/cew/data/api/...`). |
| `canonical_url` | `string` | HTTPS URL | Identifier | Persistent state settlement chart URL on `compbond.com`. |
