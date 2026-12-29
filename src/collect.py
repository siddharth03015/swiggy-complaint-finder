"""Step 1. Search Reddit through Monid's free endpoint and save the raw results.

Run: python src/collect.py
Needs MONID_API_KEY in .env. Skips searches already saved, so it is safe to re-run.
Stops if Monid no longer lists the search as free.
"""
import json
import time

from common import RAW, post_json, get_json, setting

BASE = "https://api.monid.ai"
TOOL = {"provider": "sft", "endpoint": "/free/reddit/search"}
SEARCHES = {
    "refund": "Swiggy refund",
    "care": "Swiggy customer care",
    "missing": "Swiggy missing item wrong order",
    "late": "Swiggy late delivery",
    "cancelled": "Swiggy cancelled order",
    "fees": "Swiggy platform fee charges",
    "one": "Swiggy One membership",
    "quality": "Swiggy stale food bad quality",
}


def run_search(headers, query):
    fields = {"query": query, "postedWithin": "this-year", "limit": 25}
    # Monid's docs show flat input; its connector nests it under "body". Accept either.
    for shape in ({"body": fields}, fields):
        status, run = post_json(BASE + "/v1/run", {**TOOL, "input": shape}, headers)
        if status not in (400, 422):
            break
    for _ in range(40):
        if run.get("status") not in ("READY", "RUNNING"):
            break
        time.sleep(3)
        status, run = get_json(BASE + "/v1/runs/" + run["runId"], headers)
    if run.get("status") != "COMPLETED" or "posts" not in (run.get("output") or {}):
        raise SystemExit(f"Search failed (HTTP {status}): {run.get('message') or run.get('reason') or run.get('status')}")
    return run["output"]["posts"]


def main():
    headers = {"Authorization": "Bearer " + setting("MONID_API_KEY")}
    status, info = post_json(BASE + "/v1/inspect", TOOL, headers)
    price = ((info.get("price") or {}).get("amount") or {}).get("value")
    if status != 200 or price != 0:
        raise SystemExit(f"Stopped: could not confirm the search is free (HTTP {status}, price {price}).")
    RAW.mkdir(parents=True, exist_ok=True)
    for name, query in SEARCHES.items():
        path = RAW / f"{name}.json"
        if path.exists():
            print("already saved:", name)
            continue
        posts = run_search(headers, query)
        path.write_text(json.dumps(posts, ensure_ascii=False), encoding="utf-8")
        print(f"{name}: {len(posts)} posts")


if __name__ == "__main__":
    main()
