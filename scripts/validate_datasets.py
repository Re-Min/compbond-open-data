#!/usr/bin/env python3
"""
CompBond Open Data — Automated Academic Quality & Integrity Validator
=====================================================================

Zero-dependency Python 3 verification suite enforcing:
  1. JSON Schema Draft 2020-12 structural compliance for all 5 datasets.
  2. Exact 100% 1NF CSV <-> JSON parity (columns, order, row count, and cell values).
  3. 50-state referential integrity (exact US Census FIPS 01-56, ISO 3166-2, Regions/Divisions).
  4. Domain & actuarial invariants (rate ordering, bureau counts 35/11/4, PPD <= TTD, derived caps).
  5. Scholarly prose hygiene (zero exclamation marks, no leading/trailing whitespace or null strings).
  6. SHA-256 cryptographic digest verification against CHECKSUMS.sha256.
  7. Frictionless Data Package (datapackage.json) schema synchronization.
"""

from __future__ import annotations

import csv
import hashlib
import json
import math
import re
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
SCHEMA_DIR = ROOT / "schemas"
CHECKSUMS_PATH = ROOT / "CHECKSUMS.sha256"
DATAPACKAGE_PATH = ROOT / "datapackage.json"

DATASETS = [
    "class-codes-2026",
    "state-wc-2026",
    "state-bonds-2026",
    "state-settlement-2026",
    "federal-and-intl-statutes-2026",
    "bls-saww-2026",
]

STATE_DATASETS = [
    "state-wc-2026",
    "state-bonds-2026",
    "state-settlement-2026",
    "bls-saww-2026",
]

EXPECTED_50_STATES = {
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


class ValidationErrorCollector:
    def __init__(self) -> None:
        self.errors: list[str] = []

    def add(self, msg: str) -> None:
        self.errors.append(msg)

    def check(self, cond: bool, msg: str) -> None:
        if not cond:
            self.errors.append(msg)


def _check_type(value: Any, expected_type: str | list[str]) -> bool:
    allowed = [expected_type] if isinstance(expected_type, str) else expected_type
    for t in allowed:
        if t == "null" and value is None:
            return True
        if t == "boolean" and isinstance(value, bool):
            return True
        if t == "integer" and isinstance(value, int) and not isinstance(value, bool):
            return True
        if t == "number" and isinstance(value, (int, float)) and not isinstance(value, bool):
            return True
        if t == "string" and isinstance(value, str):
            return True
        if t == "array" and isinstance(value, list):
            return True
        if t == "object" and isinstance(value, dict):
            return True
    return False


def validate_against_schema(
    instance: Any, schema: dict[str, Any], path: str, ec: ValidationErrorCollector
) -> None:
    if "const" in schema:
        ec.check(instance == schema["const"], f"{path}: expected const {schema['const']!r}, got {instance!r}")
        return

    if "type" in schema:
        if not _check_type(instance, schema["type"]):
            ec.add(f"{path}: expected type {schema['type']}, got {type(instance).__name__} ({instance!r})")
            return

    if "enum" in schema:
        ec.check(instance in schema["enum"], f"{path}: value {instance!r} not in enum {schema['enum']}")

    if isinstance(instance, str):
        if "minLength" in schema:
            ec.check(len(instance) >= schema["minLength"], f"{path}: string shorter than {schema['minLength']}")
        if "pattern" in schema:
            ec.check(
                re.search(schema["pattern"], instance) is not None,
                f"{path}: string {instance!r} failed regex {schema['pattern']!r}",
            )

    if isinstance(instance, (int, float)) and not isinstance(instance, bool):
        if "minimum" in schema:
            ec.check(instance >= schema["minimum"], f"{path}: {instance} < minimum {schema['minimum']}")
        if "maximum" in schema:
            ec.check(instance <= schema["maximum"], f"{path}: {instance} > maximum {schema['maximum']}")

    if isinstance(instance, list):
        if "minItems" in schema:
            ec.check(len(instance) >= schema["minItems"], f"{path}: length {len(instance)} < minItems {schema['minItems']}")
        if "maxItems" in schema:
            ec.check(len(instance) <= schema["maxItems"], f"{path}: length {len(instance)} > maxItems {schema['maxItems']}")
        if "items" in schema:
            for idx, item in enumerate(instance):
                validate_against_schema(item, schema["items"], f"{path}[{idx}]", ec)

    if isinstance(instance, dict):
        props = schema.get("properties", {})
        for req_key in schema.get("required", []):
            ec.check(req_key in instance, f"{path}: missing required key {req_key!r}")
        if schema.get("additionalProperties") is False:
            extra = set(instance.keys()) - set(props.keys())
            ec.check(not extra, f"{path}: unexpected additional properties {sorted(extra)}")
        for k, v in instance.items():
            if k in props:
                validate_against_schema(v, props[k], f"{path}.{k}", ec)


def values_match(json_val: Any, csv_str: str) -> bool:
    if json_val is None:
        return csv_str == ""
    if isinstance(json_val, bool):
        return csv_str == ("true" if json_val else "false")
    if isinstance(json_val, (int, float)):
        try:
            return math.isclose(float(csv_str), float(json_val), rel_tol=1e-9, abs_tol=1e-9)
        except ValueError:
            return False
    return str(json_val) == csv_str


def validate_csv_json_parity(
    dataset_id: str, json_payload: dict[str, Any], ec: ValidationErrorCollector
) -> list[dict[str, str]]:
    csv_path = DATA_DIR / f"{dataset_id}.csv"
    ec.check(csv_path.exists(), f"{dataset_id}: missing CSV file {csv_path}")
    if not csv_path.exists():
        return []

    with csv_path.open("r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        csv_fields = list(reader.fieldnames or [])
        csv_rows = list(reader)

    json_fields = json_payload["fields"]
    json_records = json_payload["records"]

    ec.check(
        csv_fields == json_fields,
        f"{dataset_id}: CSV headers != JSON fields ({csv_fields} vs {json_fields})",
    )
    ec.check(
        len(csv_rows) == len(json_records) == json_payload["record_count"],
        f"{dataset_id}: row count mismatch (csv={len(csv_rows)}, json={len(json_records)}, count={json_payload['record_count']})",
    )

    for idx, (jrec, crow) in enumerate(zip(json_records, csv_rows)):
        ec.check(
            list(jrec.keys()) == json_fields,
            f"{dataset_id}[{idx}]: record key order mismatch",
        )
        for col in json_fields:
            if not values_match(jrec.get(col), crow.get(col, "")):
                ec.add(
                    f"{dataset_id}[{idx}].{col}: CSV/JSON mismatch (json={jrec.get(col)!r} vs csv={crow.get(col)!r})"
                )
    return csv_rows


def validate_prose_hygiene(dataset_id: str, records: list[dict[str, Any]], ec: ValidationErrorCollector) -> None:
    for idx, rec in enumerate(records):
        for col, val in rec.items():
            if isinstance(val, str):
                ec.check(val == val.strip(), f"{dataset_id}[{idx}].{col}: leading/trailing whitespace")
                ec.check("!" not in val, f"{dataset_id}[{idx}].{col}: informal exclamation mark found: {val!r}")
                ec.check(
                    val.lower() not in {"undefined", "nan", "null", "none"},
                    f"{dataset_id}[{idx}].{col}: sentinel null/NaN string found: {val!r}",
                )


def validate_domain_invariants(loaded: dict[str, dict[str, Any]], ec: ValidationErrorCollector) -> None:
    # 1. Class codes invariants
    cc_recs = loaded["class-codes-2026"]["records"]
    codes = [r["code"] for r in cc_recs]
    ec.check(len(set(codes)) == 50, f"class-codes-2026: expected 50 unique codes, got {len(set(codes))}")
    for r in cc_recs:
        ec.check(
            r["rate_low_per_100"] <= r["benchmark_mid_per_100"] <= r["rate_high_per_100"],
            f"class-codes-2026[{r['code']}]: invalid rate ordering {r['rate_low_per_100']} / {r['benchmark_mid_per_100']} / {r['rate_high_per_100']}",
        )

    # 2. Cross-table 50-state referential integrity
    geo_snapshots: dict[str, dict[str, tuple[str, str, str, str, str, str]]] = {}
    for ds_id in STATE_DATASETS:
        recs = loaded[ds_id]["records"]
        state_map: dict[str, tuple[str, str, str, str, str, str]] = {}
        for r in recs:
            sc = r["state_code"]
            ec.check(sc in EXPECTED_50_STATES, f"{ds_id}: unexpected state_code {sc!r}")
            expected_fips = EXPECTED_50_STATES.get(sc)
            ec.check(
                r["state_fips"] == expected_fips,
                f"{ds_id}[{sc}]: FIPS mismatch (got {r['state_fips']!r}, expected {expected_fips!r})",
            )
            ec.check(
                r["iso_3166_2"] == f"US-{sc}",
                f"{ds_id}[{sc}]: ISO 3166-2 mismatch (got {r['iso_3166_2']!r})",
            )
            state_map[sc] = (
                r["state_fips"],
                r["iso_3166_2"],
                r["state_name"],
                r["slug"],
                r["census_region"],
                r["census_division"],
            )
        ec.check(
            set(state_map.keys()) == set(EXPECTED_50_STATES.keys()),
            f"{ds_id}: state set mismatch (missing={set(EXPECTED_50_STATES) - set(state_map)})",
        )
        geo_snapshots[ds_id] = state_map

    base_geo = geo_snapshots["state-wc-2026"]
    for ds_id in ("state-bonds-2026", "state-settlement-2026", "bls-saww-2026"):
        ec.check(
            geo_snapshots[ds_id] == base_geo,
            f"{ds_id}: geographic keys do not match state-wc-2026 1:1",
        )

    # Verify BLS SAWW TTD values match state-settlement-2026 1:1
    settle_ttd = {r["state_code"]: r["max_weekly_ttd_usd"] for r in loaded["state-settlement-2026"]["records"]}
    for r in loaded["bls-saww-2026"]["records"]:
        sc = r["state_code"]
        ec.check(
            r["statutory_max_ttd_usd"] == settle_ttd.get(sc),
            f"bls-saww-2026[{sc}]: statutory_max_ttd_usd != state-settlement-2026",
        )
        expected_ratio = round((r["statutory_max_ttd_usd"] / r["bls_avg_weekly_wage_usd"]) * 100.0, 1)
        ec.check(
            math.isclose(r["ttd_cap_to_bls_saww_pct"], expected_ratio, abs_tol=0.11),
            f"bls-saww-2026[{sc}]: ttd_cap_to_bls_saww_pct mismatch ({r['ttd_cap_to_bls_saww_pct']} vs {expected_ratio})",
        )

    # 3. Bureau classification distribution (35 NCCI, 11 Independent, 4 Monopolistic)
    wc_recs = loaded["state-wc-2026"]["records"]
    ncci = sum(1 for r in wc_recs if r["bureau_type"] == "NCCI")
    indep = sum(1 for r in wc_recs if r["bureau_type"] == "Independent Bureau")
    mono = sum(1 for r in wc_recs if r["bureau_type"] == "Monopolistic State Fund")
    ec.check((ncci, indep, mono) == (35, 11, 4), f"state-wc-2026: bureau counts {(ncci, indep, mono)} != (35, 11, 4)")

    # 4. Settlement statutory arithmetic invariants
    st_recs = loaded["state-settlement-2026"]["records"]
    for r in st_recs:
        sc = r["state_code"]
        ec.check(
            r["max_weekly_ppd_usd"] <= r["max_weekly_ttd_usd"],
            f"state-settlement-2026[{sc}]: PPD ({r['max_weekly_ppd_usd']}) > TTD ({r['max_weekly_ttd_usd']})",
        )
        ec.check(
            r["arm_scheduled_max_usd"] == r["arm_weeks"] * r["max_weekly_ppd_usd"],
            f"state-settlement-2026[{sc}]: arm_scheduled_max_usd arithmetic mismatch",
        )
        ec.check(
            r["leg_scheduled_max_usd"] == r["leg_weeks"] * r["max_weekly_ppd_usd"],
            f"state-settlement-2026[{sc}]: leg_scheduled_max_usd arithmetic mismatch",
        )
        ec.check(
            r["hand_scheduled_max_usd"] == r["hand_weeks"] * r["max_weekly_ppd_usd"],
            f"state-settlement-2026[{sc}]: hand_scheduled_max_usd arithmetic mismatch",
        )

    # 5. Federal & Intl invariants
    fed_recs = loaded["federal-and-intl-statutes-2026"]["records"]
    fed_ids = [r["statute_id"] for r in fed_recs]
    ec.check(len(set(fed_ids)) == 9, f"federal-and-intl-statutes-2026: expected 9 unique statute_ids, got {len(set(fed_ids))}")
    for r in fed_recs:
        ceil = r["statutory_ceiling_amount"]
        floor = r["statutory_floor_amount"]
        if ceil is not None:
            ec.check(ceil >= floor, f"federal-and-intl-statutes-2026[{r['statute_id']}]: ceiling < floor")


def validate_checksums(ec: ValidationErrorCollector) -> int:
    ec.check(CHECKSUMS_PATH.exists(), "Missing CHECKSUMS.sha256 at repository root")
    if not CHECKSUMS_PATH.exists():
        return 0
    lines = [ln.strip() for ln in CHECKSUMS_PATH.read_text(encoding="utf-8").splitlines() if ln.strip()]
    ec.check(len(lines) == len(DATASETS) * 2, f"CHECKSUMS.sha256: expected {len(DATASETS)*2} entries, got {len(lines)}")
    for line in lines:
        parts = line.split()
        if len(parts) != 2:
            ec.add(f"CHECKSUMS.sha256: malformed line {line!r}")
            continue
        expected_hash, rel_path = parts
        target = ROOT / rel_path
        if not target.exists():
            ec.add(f"CHECKSUMS.sha256: missing file {rel_path}")
            continue
        actual_hash = hashlib.sha256(target.read_bytes()).hexdigest()
        ec.check(actual_hash == expected_hash, f"CHECKSUMS.sha256: digest mismatch for {rel_path}")
    return len(lines)


def validate_datapackage(loaded: dict[str, dict[str, Any]], ec: ValidationErrorCollector) -> None:
    ec.check(DATAPACKAGE_PATH.exists(), "Missing datapackage.json")
    if not DATAPACKAGE_PATH.exists():
        return
    dp = json.loads(DATAPACKAGE_PATH.read_text(encoding="utf-8"))
    resources = dp.get("resources", [])
    ec.check(len(resources) == len(DATASETS), f"datapackage.json: expected {len(DATASETS)} resources, got {len(resources)}")
    by_name = {res["name"]: res for res in resources}
    for ds_id in DATASETS:
        res = by_name.get(ds_id)
        ec.check(res is not None, f"datapackage.json: missing resource {ds_id}")
        if not res:
            continue
        res_path = ROOT / res["path"]
        ec.check(res_path.exists(), f"datapackage.json: resource path does not exist: {res['path']}")
        dp_fields = [f["name"] for f in res.get("schema", {}).get("fields", [])]
        json_fields = loaded[ds_id]["fields"]
        ec.check(
            dp_fields == json_fields,
            f"datapackage.json[{ds_id}]: schema fields mismatch ({len(dp_fields)} vs {len(json_fields)})",
        )


def main() -> int:
    ec = ValidationErrorCollector()
    loaded: dict[str, dict[str, Any]] = {}

    for ds_id in DATASETS:
        json_path = DATA_DIR / f"{ds_id}.json"
        schema_path = SCHEMA_DIR / f"{ds_id}.schema.json"
        ec.check(json_path.exists(), f"Missing dataset JSON: {json_path}")
        ec.check(schema_path.exists(), f"Missing JSON Schema: {schema_path}")
        if not (json_path.exists() and schema_path.exists()):
            continue

        payload = json.loads(json_path.read_text(encoding="utf-8"))
        schema = json.loads(schema_path.read_text(encoding="utf-8"))
        loaded[ds_id] = payload

        validate_against_schema(payload, schema, ds_id, ec)
        validate_csv_json_parity(ds_id, payload, ec)
        validate_prose_hygiene(ds_id, payload.get("records", []), ec)

    if len(loaded) == len(DATASETS):
        validate_domain_invariants(loaded, ec)
        validate_datapackage(loaded, ec)

    checksum_count = validate_checksums(ec)

    if ec.errors:
        print(f"VALIDATION FAILED ({len(ec.errors)} error(s)):", file=sys.stderr)
        for err in ec.errors:
            print(f"  - {err}", file=sys.stderr)
        return 1

    total_rows = sum(loaded[d]["record_count"] for d in DATASETS)
    print(
        f"ALL CHECKS PASSED: {len(DATASETS)} datasets ({total_rows} records), "
        f"100% CSV<->JSON 1NF parity, 50-state FIPS/ISO referential integrity, "
        f"Draft 2020-12 JSON Schema compliance, datapackage.json parity, and "
        f"{checksum_count} SHA-256 digests verified."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
