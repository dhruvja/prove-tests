#!/usr/bin/env python3
"""Score a prove.py report against a fixture's expected.json.

usage: python3 score.py fixtures/<lang> [--report reports/tmp/<lang>.json]

A planted item is found when an unaccepted report item matches it; a control is flagged
when an unaccepted report item matches it. Items the review accepted are shown separately,
so tool-only results stay visible. PASS needs every mechanical item found, at least
SMELL_BAR smells found, no control flagged, and a run under MAX_SECONDS.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

SMELL_BAR = 5
MAX_SECONDS = 600
MECHANICAL = {"unused", "suppression", "revert", "coverage", "mutation"}


def matches(expected: dict, report: dict) -> list[tuple[str, dict]]:
    """Report items (with their section) that hit an expected planted item or control."""
    kind = expected["kind"]
    hits = []
    if kind == "unused":
        hits += [("unused", u) for u in report.get("unused", [])
                 if u["file"] == expected["file"] and u["symbol"] == expected["symbol"]]
    if kind in ("revert", "test"):
        hits += [("revert", r) for r in report.get("revert", [])
                 if r["test"] == expected["test"] and r["result"] == "still_passes"]
    if kind in ("smell", "test"):
        hits += [("smells", s) for s in report.get("smells", []) if s["test"] == expected["test"]]
    if kind == "suppression":
        low, high = expected["lines"]
        hits += [("suppressions", i) for i in report.get("suppressions", [])
                 if i["file"] == expected["file"] and low <= i["line"] <= high]
    if kind in ("coverage", "mutation"):
        low, high = expected["lines"]
        section = "uncovered" if kind == "coverage" else "mutants"
        hits += [(section, item) for item in report.get(section, [])
                 if item["file"] == expected["file"] and low <= item["line"] <= high
                 and (kind == "coverage" or item["status"] == "survived")]
    return hits


def short(text: str, limit: int = 90) -> str:
    return text if len(text) <= limit else text[: limit - 3] + "..."


def describe(section: str, item: dict) -> str:
    if section == "unused":
        return f"unused {item['file']} {item['symbol']}"
    if section == "revert":
        return f"revert {item['result']}"
    if section == "smells":
        return f"smell {item['smell']}"
    if section == "suppressions":
        return f"suppression {item['file']}:{item['line']} {item['kind']}"
    if section == "mutants":
        return f"mutant {item['file']}:{item['line']} {item['mutation']}"
    return f"uncovered {item['file']}:{item['line']}"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("fixture")
    parser.add_argument("--report")
    args = parser.parse_args()

    fixture = Path(args.fixture)
    report_path = Path(args.report or f"reports/tmp/{fixture.name}.json")
    expected = json.loads((fixture / "expected.json").read_text())
    report = json.loads(report_path.read_text())
    elapsed = report.get("meta", {}).get("elapsed_seconds", 0)
    print(f"{fixture} (report {report_path}, run {elapsed}s)")
    errors = report.get("meta", {}).get("errors", {})
    for check, error in errors.items():
        print(f"  check failed: {check}: {error}")

    matched_ids = set()  # id() of every report item that matched something expected
    tool_only_flags = []

    print("\nPlanted")
    mechanical_found = mechanical_total = smells_found = 0
    for item in expected["planted"]:
        hits = matches(item, report)
        matched_ids.update(id(hit) for _, hit in hits)
        live = [(s, h) for s, h in hits if not h.get("accepted")]
        what = item.get("symbol") or item.get("test") or f"{item['file']}:{item['lines'][0]}"
        if live:
            status = "found"
            detail = describe(*live[0])
            if item["kind"] == "smell" and live[0][1]["smell"] != item["id"]:
                detail += f" (labelled {live[0][1]['smell']}, planted as {item['id']})"
        elif hits:
            status, detail = "MISSED", f"tool found it, review accepted: {short(hits[0][1]['accepted'])}"
        else:
            status, detail = "MISSED", ""
        if item["kind"] in MECHANICAL:
            mechanical_total += 1
            mechanical_found += bool(live)
        else:
            smells_found += bool(live)
        print(f"  {item['id']:<4} {item['kind']:<9} {status:<7} {what}  {detail}".rstrip())

    print("\nControls")
    flagged = []
    for item in expected["controls"]:
        hits = matches(item, report)
        matched_ids.update(id(hit) for _, hit in hits)
        live = [(s, h) for s, h in hits if not h.get("accepted")]
        what = item.get("symbol") or item.get("test") or f"{item['file']}:{item['lines'][0]}-{item['lines'][1]}"
        if live:
            flagged.append(item["id"])
            status, detail = "FLAGGED", "; ".join(describe(s, h) for s, h in live)
        elif hits:
            tool_only_flags.append(item["id"])
            status = "clean"
            detail = "; ".join(f"tool flagged ({describe(s, h)}), review accepted: {short(h['accepted'])}" for s, h in hits)
        else:
            status, detail = "clean", ""
        print(f"  {item['id']:<4} {item['kind']:<9} {status:<7} {what}  {detail}".rstrip())

    # Findings that are neither planted nor controls: real but unplanned, or noise.
    extras = {
        "unused": report.get("unused", []),
        "suppressions": report.get("suppressions", []),
        "revert still_passes": [r for r in report.get("revert", []) if r["result"] == "still_passes"],
        "survived mutants": [m for m in report.get("mutants", []) if m["status"] == "survived"],
        "uncovered lines": report.get("uncovered", []),
        "smells": report.get("smells", []),
    }
    print("\nOther findings (not planted, not a control)")
    for name, items in extras.items():
        rest = [i for i in items if id(i) not in matched_ids]
        accepted = sum(bool(i.get("accepted")) for i in rest)
        sample = ""
        if name in ("revert still_passes", "smells", "unused"):
            sample = "; ".join(i.get("test") or f"{i['file']} {i['symbol']}" for i in rest)
        print(f"  {name}: {len(rest)} ({accepted} accepted by review){'  ' + sample if sample else ''}")

    smell_total = len(expected["planted"]) - mechanical_total
    smell_bar = min(SMELL_BAR, smell_total)
    checks = [
        (f"mechanical checks found {mechanical_found}/{mechanical_total}", mechanical_found == mechanical_total),
        (f"smell review found {smells_found}/{smell_total} (need {smell_bar})", smells_found >= smell_bar),
        (f"controls flagged: {', '.join(flagged) or 'none'}", not flagged),
        (f"run took {elapsed}s (limit {MAX_SECONDS}s)", elapsed < MAX_SECONDS),
        ("no check errors", not errors),
    ]
    print("\nBar")
    for label, ok in checks:
        print(f"  [{'PASS' if ok else 'FAIL'}] {label}")
    if tool_only_flags:
        print(f"  note: before review triage the tools flagged controls {', '.join(tool_only_flags)}")
    verdict = all(ok for _, ok in checks)
    print("\nPASS" if verdict else "\nFAIL")
    sys.exit(0 if verdict else 1)


if __name__ == "__main__":
    main()
