# CompBond Academic Vertical Package #2 — US Workplace Safety, Wages & OSHA Panel (2019–2026)

- **Live Kaggle Dataset**: [https://www.kaggle.com/datasets/compbond/us-workplace-safety-wages-osha-panel](https://www.kaggle.com/datasets/compbond/us-workplace-safety-wages-osha-panel)
- **Live Executable Kaggle Notebook (6 Charts & Econometrics)**: [https://www.kaggle.com/code/compbond/us-workplace-safety-wages-osha-econometrics](https://www.kaggle.com/code/compbond/us-workplace-safety-wages-osha-econometrics)
- **Parent Open Data Archive (Zenodo Concept DOI)**: [`10.5281/zenodo.24745495`](https://doi.org/10.5281/zenodo.24745495) (v2 Release DOI: [`10.5281/zenodo.24822180`](https://zenodo.org/records/24822180))
- **CompBond Interactive Portal**: [https://compbond.com/open-data](https://compbond.com/open-data)

## Contents (4 CSV Tables · 791 Rows · 91 Documented Columns)

| File | Rows | Cols | Description |
| --- | --: | --: | --- |
| `bls-soii-46-naics-injury-panel-2021-2025.csv` | 230 | 20 | 46 private NAICS industries × 5 years (2021–2025), BLS SOII Public API v1 (`is_leaf_industry` + `DAFW ≤ DART ≤ TRC` verified; 1 transparent BLS RSE suppression cell: NAICS `238320`, 2022 DAFW) |
| `bls-qcew-51-jurisdiction-panel-2019-2026.csv` | 459 | 25 | Balanced 50 states + DC × 9 periods (2019–2025 annual + live 2026 Q1 Rev 1 + 2026 Q2), BLS QCEW Open Data APIs (`40` CIPSEA `disclosure_code='N'` cells coded `null`: 17 in 2025, 14 in 2026 Q1 Rev 1, 9 in 2026 Q2) |
| `state-wage-inflation-and-wc-adequacy-2019-2026.csv` | 51 | 30 | Regression-ready master cross-section: 6-yr SAWW growth/CAGR, 2024 construction wage premium (51/51 disclosed), Oregon DCBS CY 2024 index (2-decimal exact format), rating regimes & exact-cent triple 2026 TTD adequacy (2025 Annual / 2026 Q1 Rev 1 / bonus-free 2026 Q2) |
| `oregon-dcbs-wc-rate-ranking-2024.csv` | 51 | 16 | Verbatim Table 1 of Oregon DCBS Report 440-2083 (CY 2024 & CY 2022) |
| `analyze_workplace_safety_panel.py` | — | — | Zero-dependency Python 3.9+ 7-point QA auditor & econometric reproduction suite (`--json` supported) |
| `notebook/us-workplace-safety-wages-osha-econometrics.ipynb` | — | — | Public 6-chart Kaggle replication notebook |
| `dataset-cover.png` | — | — | Bespoke 1200×600 editorial banner uploaded to Kaggle cover slot |
| `CHECKSUMS.sha256` | — | — | SHA-256 verification digests for all 4 CSV files |

## Reproducible Maintenance Commands

```bash
# 1. Re-fetch 46 NAICS from live BLS SOII API v1 and rebuild all 4 CSV tables + SHA-256
python3 scripts/build_workplace_safety_vertical.py

# 2. Run 7-point QA integrity audit + full econometric reproduction locally
python3 kaggle-verticals/us-workplace-safety-wages-osha-panel/analyze_workplace_safety_panel.py

# 3. Sync new version + 88-column scholarly metadata + cover image to Kaggle
python3 scripts/publish_workplace_safety_kaggle.py -m "Quarterly BLS QCEW/SOII refresh"
```
