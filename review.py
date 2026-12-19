"""Read an account export and print review findings as JSON."""
import argparse
import csv
from datetime import date
import json

FIELDS = ("account", "kind", "privileged", "owner", "last_used")


def review(rows, as_of, days=90):
    """Review active accounts. Reject invalid input before returning any findings."""
    if days < 1:
        raise ValueError("days must be positive")
    findings = []
    seen = set()
    for number, row in enumerate(rows, 2):
        if set(row) != set(FIELDS) or None in row.values():
            raise ValueError(f"row {number}: invalid columns")
        account, kind, privileged, owner, used = (row[k].strip() for k in FIELDS)
        if not account or account in seen:
            raise ValueError(f"row {number}: missing or duplicate account")
        seen.add(account)
        if kind not in ("human", "service") or privileged not in ("yes", "no"):
            raise ValueError(f"row {number}: invalid kind or privilege flag")
        reasons = []
        if privileged == "yes":
            reasons.append("privileged_review")
        if not owner:
            reasons.append("missing_owner")
        if not used:
            reasons.append("unknown_activity")
        else:
            try:
                age = (as_of - date.fromisoformat(used)).days
            except ValueError:
                raise ValueError(f"row {number}: invalid last_used date") from None
            if age < 0:
                raise ValueError(f"row {number}: future activity")
            if age >= days:
                reasons.append("stale_activity")
        if reasons:
            findings.append(dict(account=account, kind=kind, reasons=reasons))
    return findings


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv_file")
    parser.add_argument("--as-of", type=date.fromisoformat, required=True)
    parser.add_argument("--days", type=int, default=90)
    args = parser.parse_args()
    try:
        with open(args.csv_file, encoding="utf-8-sig", newline="") as source:
            reader = csv.DictReader(source, strict=True)
            if reader.fieldnames != list(FIELDS):
                raise ValueError("expected header " + ",".join(FIELDS))
            print(json.dumps(review(reader, args.as_of, args.days), indent=2))
    except (ValueError, OSError, csv.Error) as error:
        parser.error(str(error))
