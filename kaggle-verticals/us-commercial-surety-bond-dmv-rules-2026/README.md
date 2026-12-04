# US 50-State Surety Bond, Contractor License & DMV Title Regulatory Data (2026)

- **Kaggle Dataset**: [`compbond/us-commercial-surety-bond-dmv-rules-2026`](https://www.kaggle.com/datasets/compbond/us-commercial-surety-bond-dmv-rules-2026)
- **Companion Executable Notebook (4 CAVS 2.0 Plates · 8 Panels)**: [`compbond/us-50-state-surety-bond-contractor-dmv-analysis`](https://www.kaggle.com/code/compbond/us-50-state-surety-bond-contractor-dmv-analysis)
- **Interactive Bond Tools & State Directories**: [compbond.com/bonds](https://compbond.com/bonds) · [Bonded Title](https://compbond.com/bonds/bonded-title) · [Contractor License](https://compbond.com/bonds/contractor-license) · [Auto Dealer](https://compbond.com/bonds/auto-dealer)
- **Permanent Zenodo Concept DOI**: `10.5281/zenodo.24745495` ([v2 Archive](https://zenodo.org/records/24822180))
- **License**: CC BY-SA 4.0 (Kaggle) / CC BY 4.0 (upstream CompBond Open Data tables)

## Relational Table Inventory (4 1NF Tables · 168 Rows · 106 Documented Columns)

| File | Rows | Cols | Primary Key | Scope |
| --- | --: | --: | --- | --- |
| `state-contractor-license-bonds-2026.csv` | 50 | 31 | `state_fips` | 50-state contractor license bond limits, statutory scope, filing channel, non-resident tax bonds, cancellation rules & rejection traps |
| `state-auto-dealer-bonds-dmv-2026.csv` | 50 | 28 | `state_fips` | 50-state DMV/DOR auto dealer bond tiers, official form numbers, renewal cycles, pre-licensing education & underwriting pitfalls |
| `state-dmv-bonded-title-rules-2026.csv` | 50 | 27 | `state_fips` | 50-state DMV bonded vehicle title regimes (38 statutory states vs. 12 court-order-only states), multipliers (`1x/1.5x/2x`), terms (`3–5 yrs`), VIN rules & brand removal |
| `federal-commercial-surety-statutes-2026.csv` | 18 | 20 | `statute_rule_id` | 15 federal commercial surety statutes (FMCSA BMC-84/85 `49 CFR § 387.307`, ERISA § 412 Form 5500-SF Line 10c & Schedule I/H Line 4e, CBP `19 CFR § 113.13`, SBA `$9M/$14M`, Miller Act, Circular 570) + 3 landmark state bond statutes |
| `CHECKSUMS.sha256` | — | — | Digests | SHA-256 hashes for all four CSV tables |

## Local Verification & Reproduction

```bash
# Recompile all 4 CSVs from source TypeScript & CSV registries
node scripts/build_surety_regulatory_vertical.mjs

# Run zero-dependency 8-point QA auditor & empirical analyzer
python3 kaggle-verticals/us-commercial-surety-bond-dmv-rules-2026/analyze_surety_regulatory_panel.py

# Render CAVS 2.0 2400x1200 Retina cover PNG
node scripts/generate_kaggle_covers.mjs
```
