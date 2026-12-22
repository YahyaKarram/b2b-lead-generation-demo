#!/usr/bin/env python3
"""Score a list of companies against an ideal-customer profile and rank them.

Demonstration project for portfolio purposes. All sample data is synthetic and
the "signals" are invented; nothing here comes from a real client engagement.

Usage:
    python3 lead_pipeline.py --input data/companies.json --config config/icp.json \
        --output data/ranked_leads.csv
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path


def load_json(path: str) -> dict:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def score_company(company: dict, icp: dict) -> tuple[int, list[str]]:
    """Return a 0-100 score and the reasons behind it."""
    score = 0
    reasons: list[str] = []

    if company.get("industry") in icp["industries"]:
        score += 30
        reasons.append("industry match")
    else:
        reasons.append("industry outside profile")

    employees = company.get("employees", 0)
    low, high = icp["employee_range"]
    if low <= employees <= high:
        score += 25
        reasons.append(f"headcount in range ({employees})")
    elif employees < low:
        score += 10
        reasons.append("too small for a first engagement")
    else:
        score += 5
        reasons.append("too large, likely in-house team")

    if company.get("country") in icp["countries"]:
        score += 15
        reasons.append("target country")
    else:
        score += 5
        reasons.append("other country")

    matched_signals = [s for s in icp["signals"] if company.get("signals", {}).get(s)]
    if matched_signals:
        score += min(20, 7 * len(matched_signals))
        reasons.append("signals: " + ", ".join(matched_signals))

    if company.get("contact_email"):
        score += 10
        reasons.append("direct contact available")
    else:
        reasons.append("no direct contact")

    return min(score, 100), reasons


def tier(score: int) -> str:
    if score >= 70:
        return "A"
    if score >= 45:
        return "B"
    return "C"


def main() -> int:
    parser = argparse.ArgumentParser(description="Rank companies against an ICP.")
    parser.add_argument("--input", default="data/companies.json")
    parser.add_argument("--config", default="config/icp.json")
    parser.add_argument("--output", default="data/ranked_leads.csv")
    args = parser.parse_args()

    try:
        companies = load_json(args.input)["companies"]
        icp = load_json(args.config)
    except (OSError, KeyError, json.JSONDecodeError) as exc:
        print(f"Could not read input: {exc}", file=sys.stderr)
        return 1

    rows = []
    for company in companies:
        score, reasons = score_company(company, icp)
        rows.append({
            "company": company["name"],
            "country": company.get("country", ""),
            "industry": company.get("industry", ""),
            "employees": company.get("employees", ""),
            "score": score,
            "tier": tier(score),
            "contact_email": company.get("contact_email", ""),
            "why": " | ".join(reasons),
        })

    rows.sort(key=lambda r: (-r["score"], r["company"]))
    with Path(args.output).open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)

    counts = {t: sum(1 for r in rows if r["tier"] == t) for t in ("A", "B", "C")}
    print(f"{len(rows)} companies scored: {counts['A']} tier A, {counts['B']} tier B, {counts['C']} tier C")
    print(f"written: {args.output}\n")
    print(f"{'company':28} {'tier':4} {'score':5} why")
    for row in rows[:6]:
        print(f"{row['company'][:28]:28} {row['tier']:4} {row['score']:<5} {row['why'][:70]}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
