"""Step 4. Compare your own labels with the AI's, and save the agreement figure.

Run: python src/evaluate.py private/swiggy_check_30.csv
Fill in my_category (A-G), my_severity (1-3) and support_failed before running.
"""
import json
import sys
from collections import Counter

from common import DATA, read_csv
from taxonomy import CATEGORIES

NAMES = {name.lower(): letter for letter, name in CATEGORIES.items()}


def to_letter(value):
    value = value.strip().rstrip("?").strip()
    return value.upper() if value.upper() in CATEGORIES else NAMES.get(value.lower())


def kappa(pairs):
    """Agreement after removing what two people would match on by luck. 1 = perfect, 0 = luck."""
    total = len(pairs)
    agree = sum(a == b for a, b in pairs) / total
    mine, ai = Counter(a for a, _ in pairs), Counter(b for _, b in pairs)
    luck = sum(mine[k] * ai[k] for k in mine) / total ** 2
    return 1.0 if luck == 1 else (agree - luck) / (1 - luck)


def main(path, labels_path=DATA / "labels.csv", out=DATA / "agreement.json"):
    labels = {row["id"]: row for row in read_csv(labels_path)}
    pairs, severity, support, unknown = [], [], [], []
    for row in read_csv(path):
        if not row["my_category"].strip():
            continue
        letter, ai = to_letter(row["my_category"]), labels.get(row["id"])
        if not letter or not ai:
            unknown.append(row["id"])
            continue
        pairs.append((letter, ai["category"]))
        if row["my_severity"].strip():
            severity.append(row["my_severity"].strip() == ai["severity"])
        if row["support_failed"].strip():
            support.append(row["support_failed"].strip().lower() == ai["support_failed"])
        if letter != ai["category"]:
            print(f"#{row['id']}: you {letter}, AI {ai['category']} | {row['title'][:70]}")
    if unknown:
        print("Could not read rows:", ", ".join(unknown))
    if not pairs:
        raise SystemExit("No filled-in rows found.")
    share = lambda items: round(100 * sum(items) / len(items)) if items else None
    result = {"rows_checked": len(pairs), "category_agreement_pct": share([a == b for a, b in pairs]),
              "category_kappa": round(kappa(pairs), 2), "severity_agreement_pct": share(severity),
              "support_agreement_pct": share(support)}
    out.write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Run: python src/evaluate.py private/swiggy_check_30.csv")
    main(sys.argv[1])
