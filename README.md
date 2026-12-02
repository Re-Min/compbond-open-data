# 2026 US Workers' Compensation & Surety Bond Open Datasets (CC BY 4.0)

[![License: CC BY 4.0](https://img.shields.io/badge/License-CC_BY_4.0-0D5C48.svg)](https://creativecommons.org/licenses/by/4.0/)
[![Data Year: 2026](https://img.shields.io/badge/Data_Year-2026-0F2438.svg)](https://compbond.com/reports/2026-us-workers-comp-surety-index)
[![Jurisdictions: 50 US States](https://img.shields.io/badge/Coverage-50_US_States-1E3A5F.svg)](https://compbond.com/methodology)

Machine-readable public benchmark datasets compiled by **[CompBond](https://compbond.com)** (operated by **Prepflora Ltd**, UK Company No. [17274007](https://find-and-update.company-information.service.gov.uk/company/17274007)) covering **50 core US workers' compensation class codes**, **all 50 US state rating bureaus & ghost policy rules**, **50-state statutory surety bond limits**, and **50-state injured-worker TTD/PPD benefit ceilings & scheduled body-part payout charts**.

- **Annual Research Study**: [2026 US Workers' Compensation & Surety Bond 50-State Cost Index](https://compbond.com/reports/2026-us-workers-comp-surety-index)
- **Methodology & Live Canonical Feeds**: [compbond.com/methodology](https://compbond.com/methodology)
- **LLM-Ready Full Markdown Tables**: [compbond.com/llms-full.txt](https://compbond.com/llms-full.txt)
- **Decision Comparison Guides**: [compbond.com/compare](https://compbond.com/compare)

---

## 2026 Executive Benchmark Highlights

| Benchmark Dimension | 2026 Cross-State Finding | Canonical Reference |
| --- | --- | --- |
| **State Workers' Comp Cost Spread** | **2.2x spread** in relative manual cost index — **California (1.48x)** vs. **Indiana (0.68x)** | [50-State Cost Index](https://compbond.com/reports/2026-us-workers-comp-surety-index) |
| **Class Code Rate Spread** | **82x spread** between Clerical Office (**Code 8810**) and Commercial Roofing (**Code 5551**) | [50 Class Codes Directory](https://compbond.com/class-codes) |
| **Weekly TTD Benefit Ceiling Gap** | **3.5x spread** — **Iowa ($2,287/wk)** vs. **Mississippi ($648/wk)** (tax-free under IRC § 104) | [50-State Settlement Charts](https://compbond.com/settlement-chart) |
| **Workers' Comp Bureau Structure** | **35 NCCI states**, **11 Independent Bureaus** (CA, NY, PA, DE, NJ, MA, MN, WI, MI, NC, IN), **4 Monopolistic Funds** (OH, WA, ND, WY) | [50-State Rates & Bureaus](https://compbond.com/rates-by-state) |
| **Contractor License Bonds** | **12 statewide mandatory states** (led by WA $30k General / $15k Specialty, CA $25k CSLB + $100k LLC Worker Bond, OR $25k–$80k CCB) | [50-State Contractor Bonds](https://compbond.com/bonds/contractor-license) |

---

## Dataset Inventory (`data/`)

All four tables are provided in both **CSV** (flat tabular) and **JSON** (self-describing wrapper with `publisher`, `license`, `canonicalPage`, and `records` array):

| File | Rows | Key Columns | Live Canonical Feed |
| --- | :---: | --- | --- |
| [`data/class-codes-2026.csv`](data/class-codes-2026.csv) / [`.json`](data/class-codes-2026.json) | 50 | `code`, `title`, `category`, `risk_tier`, `rate_low_per_100`, `rate_high_per_100`, `benchmark_mid_per_100`, `ca_wcirb_code`, `ny_nycirb_code`, `pa_pcrb_code`, `split_eligible`, `audit_trap`, `canonical_url` | [class-codes-2026.json](https://compbond.com/data/class-codes-2026.json) |
| [`data/state-wc-2026.csv`](data/state-wc-2026.csv) / [`.json`](data/state-wc-2026.json) | 50 | `state_code`, `state_name`, `bureau_type`, `bureau_name`, `state_agency`, `agency_url`, `coverage_threshold`, `rate_multiplier`, `ghost_policy_status`, `ghost_policy_cost_range`, `exemption_rule`, `exemption_fee_note` | [state-wc-2026.json](https://compbond.com/data/state-wc-2026.json) |
| [`data/state-bonds-2026.csv`](data/state-bonds-2026.csv) / [`.json`](data/state-bonds-2026.json) | 50 | `state_code`, `state_name`, `contractor_scope`, `contractor_bond_amount`, `contractor_bond_baseline_usd`, `contractor_board`, `dealer_bond_amount`, `dealer_bond_baseline_usd`, `bonded_title_multiplier`, `notary_bond_amount`, `notary_term` | [state-bonds-2026.json](https://compbond.com/data/state-bonds-2026.json) |
| [`data/state-settlement-2026.csv`](data/state-settlement-2026.csv) / [`.json`](data/state-settlement-2026.json) | 50 | `state_code`, `state_name`, `wage_replacement_rate`, `max_weekly_ttd_usd`, `max_weekly_ppd_usd`, `waiting_period_days`, `arm_weeks`, `leg_weeks`, `hand_weeks`, `foot_weeks`, `eye_weeks`, `thumb_weeks`, `hearing_both_ears_weeks`, `impairment_system` | [state-settlement-2026.json](https://compbond.com/data/state-settlement-2026.json) |

A standard Frictionless Data Package descriptor is included at [`datapackage.json`](datapackage.json).

---

## Quick Start (Python & JavaScript)

### Python (`pandas`)

```python
import pandas as pd

wc_states = pd.read_csv("data/state-wc-2026.csv")
print(wc_states.sort_values("rate_multiplier", ascending=False)[
    ["state_code", "state_name", "bureau_type", "rate_multiplier"]
].head(10))

settlements = pd.read_csv("data/state-settlement-2026.csv")
print(settlements.sort_values("max_weekly_ttd_usd", ascending=False)[
    ["state_code", "state_name", "max_weekly_ttd_usd", "max_weekly_ppd_usd"]
].head(10))
```

### JavaScript / Node.js

```js
import fs from "node:fs";

const codes = JSON.parse(fs.readFileSync("data/class-codes-2026.json", "utf8"));
const highHazard = codes.records
  .filter((c) => c.benchmark_mid_per_100 >= 10)
  .sort((a, b) => b.benchmark_mid_per_100 - a.benchmark_mid_per_100);

console.table(highHazard.map(({ code, short_title, benchmark_mid_per_100 }) => ({
  code,
  short_title,
  benchmark_mid_per_100,
})));
```

---

## Related Free Interactive Tools & Guides on CompBond

All calculators execute 100% client-side with zero lead-capture forms:

- **Employer Workers' Comp**: [WC Premium Calculator](https://compbond.com/calculators/workers-comp) · [EMR Experience Mod Simulator](https://compbond.com/calculators/emr-experience-mod) · [Payroll Audit Calculator & 30-Day Dispute Letter Generator](https://compbond.com/calculators/workers-comp-audit) · [50-State Side-by-Side Comparator](https://compbond.com/compare-states)
- **Commercial Surety Bonds**: [Universal Surety Bond Calculator](https://compbond.com/bonds) · [ERISA Section 412 401(k) Bond Calculator](https://compbond.com/bonds/erisa-fidelity) · [FMCSA $75k BMC-84 vs. BMC-85 Guide](https://compbond.com/compare/bmc-84-vs-bmc-85) · [Bad Credit Surety Bonds (<650 FICO)](https://compbond.com/compare/bad-credit-surety-bonds)
- **Injured Worker Statutory Schedules**: [50-State Settlement Calculator](https://compbond.com/settlement-calculator) · [Impairment Rating (%) Calculator](https://compbond.com/calculators/impairment-rating) · [Stipulated Award vs. Compromise & Release (C&R)](https://compbond.com/compare/stipulated-award-vs-compromise-and-release) · [Español EE.UU. (/es)](https://compbond.com/es)

---

## Citation & License

These datasets are published under the **[Creative Commons Attribution 4.0 International (CC BY 4.0)](LICENSE)** license. You are free to share, adapt, and cite them in journalism, academic papers, CPA/broker briefings, and open-source software with attribution:

**Standard Citation (APA):**
> Prepflora Ltd (CompBond). (2026). *2026 US Workers' Compensation & Surety Bond Open Datasets (50 States & 50 Core Class Codes)* [Dataset]. Compiled by Shuoyang. https://compbond.com/reports/2026-us-workers-comp-surety-index

**Markdown Attribution:**
```markdown
Data source: [CompBond 2026 US Workers' Comp & Surety Bond Open Datasets](https://compbond.com/reports/2026-us-workers-comp-surety-index) (Prepflora Ltd, CC BY 4.0).
```

See [`CITATION.cff`](CITATION.cff) for machine-readable BibTeX/APA metadata.

---

## Methodology, Source Integrity & Non-Affiliation Notice

CompBond compiles public benchmarks strictly from State Departments of Insurance, Independent Rating Bureaus (CA WCIRB, NY NYCIRB, PA PCRB, WI WCRB, MN MWCIA), Monopolistic State Funds (Ohio BWC, WA L&I, ND WSI, WY DWS), U.S. Treasury Circular 570, federal statutes (`29 U.S.C. § 1112`, `49 CFR § 387.307`, `19 CFR Part 113`), and State Workers' Compensation Acts. CompBond does **not** reproduce copyrighted private NCCI Holdings, Inc. subscriber manuals.

**Disclaimer**: CompBond is operated by **Prepflora Ltd** (UK Company No. 17274007, 82a James Carter Road, Mildenhall, Bury St. Edmunds, England, IP28 7DE). Prepflora Ltd is an independent digital reference publisher—not a licensed US insurance producer, surety underwriter, law firm, or UK FCA-regulated adviser. All values are educational statutory benchmarks; verify binding rates and legal deadlines directly with a licensed professional or state agency.

Report statutory updates or data corrections via [compbond.com/contact](https://compbond.com/contact) or by opening a GitHub Issue.
