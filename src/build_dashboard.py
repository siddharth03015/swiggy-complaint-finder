"""Step 5. Turn data/labels.csv into index.html, a single page you can host anywhere.

Run: python src/build_dashboard.py
"""
import json

from common import DATA, ROOT, read_csv
from taxonomy import CATEGORIES, FIX_AREAS


def main(labels=DATA / "labels.csv", page=ROOT / "index.html"):
    rows = read_csv(labels)
    agreement_file = DATA / "agreement.json"
    # The agreement score belongs to the reviewed data only.
    reviewed = labels == DATA / "labels.csv" and agreement_file.exists()
    agreement = json.loads(agreement_file.read_text(encoding="utf-8")) if reviewed else None
    payload = json.dumps({"rows": rows, "categories": CATEGORIES, "fixes": FIX_AREAS,
                          "agreement": agreement}, ensure_ascii=False).replace("<", "\\u003c")
    template = (ROOT / "src" / "template.html").read_text(encoding="utf-8")
    page.write_text(template.replace("__DATA__", payload), encoding="utf-8")
    print(f"{page.name} built from {len(rows)} complaints")


if __name__ == "__main__":
    main()
