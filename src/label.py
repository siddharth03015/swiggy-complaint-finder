"""Step 3. Ask an AI model to label the cleaned posts, using the fixed rubric in taxonomy.py.

Run: python src/label.py      ->  data/live_labels.csv
Works with any service that offers an OpenAI-style chat API. Set in .env:
  LLM_BASE_URL, LLM_API_KEY, LLM_MODEL
Posts go in groups of 5 to save requests. Progress is saved, so a re-run continues.
"""
import json
import re
import time

from common import DATA, PRIVATE, post_json, read_csv, setting, write_csv
from taxonomy import CATEGORIES, FIX_AREAS, RUBRIC

GROUP = 5
PAUSE = 6  # seconds between requests, to stay under free-tier speed limits
PROGRESS = PRIVATE / "label_progress.csv"
FIELDS = ["category", "severity", "support_failed", "fix_area", "sent_to_email", "summary"]


def check(item):
    """Return a clean label, or None if the model broke the rules."""
    try:
        if item["relevant"] is False:
            return {"relevant": "no", **{field: "" for field in FIELDS}}
        fix = str(item["fix_area"]).strip()
        label = {"relevant": "yes", "category": str(item["category"]).strip().upper(),
                 "severity": str(int(item["severity"])),
                 "support_failed": str(item["support_failed"]).strip().lower(),
                 "fix_area": "" if fix.lower() == "none" else fix.upper(),
                 "sent_to_email": str(item["sent_to_email"]).strip().lower(),
                 "summary": " ".join(str(item["summary"]).split())[:200]}
    except (KeyError, TypeError, ValueError):
        return None
    good = (item["relevant"] is True and label["category"] in CATEGORIES and label["severity"] in "123"
            and label["support_failed"] in ("yes", "no", "not mentioned")
            and label["fix_area"] in FIX_AREAS and label["sent_to_email"] in ("yes", "no") and label["summary"])
    return label if good else None


def parse(reply, ids):
    """Read the model's JSON list. Returns {post id: label} for the valid rows only."""
    found = re.search(r"\[.*\]", reply or "", re.S)
    try:
        items = json.loads(found.group(0))
    except (AttributeError, ValueError):
        return {}
    labels = {}
    for item in items:
        if isinstance(item, dict) and str(item.get("id")) in ids:
            label = check(item)
            if label:
                labels[str(item["id"])] = label
    return labels


def ask(url, headers, model, posts):
    content = json.dumps([{"id": p["id"], "title": p["title"], "text": p["text"]} for p in posts], ensure_ascii=False)
    body = {"model": model, "messages": [{"role": "system", "content": RUBRIC}, {"role": "user", "content": content}]}
    for wait in (15, 30, 60, 0):
        status, reply = post_json(url, body, headers)
        if status == 200:
            try:
                return parse(reply["choices"][0]["message"]["content"], {p["id"] for p in posts})
            except (KeyError, IndexError, TypeError):
                return {}
        if status in (400, 401, 403, 404):
            raise SystemExit(f"The AI service refused (HTTP {status}): {json.dumps(reply)[:300]}\nCheck the LLM settings in .env.")
        print(f"  AI service busy (HTTP {status}), waiting {wait}s")
        time.sleep(wait)
    raise SystemExit("The AI service is still busy or your free limit is used up. Progress is saved; run this again later.")


def main():
    url = setting("LLM_BASE_URL").rstrip("/") + "/chat/completions"
    headers = {"Authorization": "Bearer " + setting("LLM_API_KEY")}
    model = setting("LLM_MODEL")
    posts = read_csv(PRIVATE / "clean_posts.csv")
    done = {row["id"]: row for row in read_csv(PROGRESS)} if PROGRESS.exists() else {}
    for _ in range(2):  # the second round retries anything the model got wrong
        todo = [p for p in posts if p["id"] not in done]
        for start in range(0, len(todo), GROUP):
            for post_id, label in ask(url, headers, model, todo[start:start + GROUP]).items():
                done[post_id] = {"id": post_id, **label}
            if done:
                write_csv(PROGRESS, list(done.values()))
            print(f"  {len(done)} of {len(posts)} labelled")
            time.sleep(PAUSE)
    rows = [{"id": p["id"], "date": p["date"], "subreddit": p["subreddit"],
             **{field: done[p["id"]][field] for field in FIELDS}, "text_cut_off": p["cut_off"], "link": p["link"]}
            for p in posts if p["id"] in done and done[p["id"]]["relevant"] == "yes"]
    if not rows:
        raise SystemExit("The AI did not return any usable labels.")
    write_csv(DATA / "live_labels.csv", rows)
    print(f"Kept {len(rows)} complaints; {sum(p['id'] not in done for p in posts)} could not be labelled")


if __name__ == "__main__":
    main()
