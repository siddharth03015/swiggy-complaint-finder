"""Step 2. Merge the raw searches, drop repeats and off-topic posts, hide personal details.

Run: python src/clean.py   ->  private/clean_posts.csv
The rules catch the obvious cases only. Read the result and delete what still does not belong.
"""
import json
import re

from common import PRIVATE, RAW, write_csv

NOT_FOOD = re.compile(r"\binstamart\b|\bdineout\b|credit card|\bhdfc\b", re.I)


def hide_personal_details(text):
    text = re.sub(r"[\w.+-]+@[\w-]+\.[\w.-]+", "[email]", text or "")
    text = re.sub(r"(?<!\w)(?:/?u/|@)[\w-]+", "[user]", text)
    text = re.sub(r"(?<!\d)(?:\+?91[\s-]?)?[6-9]\d{4}[\s-]?\d{5}(?!\d)", "[phone]", text)
    return re.sub(r"\d{9,}", "[number]", text).strip()


def main():
    posts = {}
    for path in sorted(RAW.glob("*.json")):
        for post in json.loads(path.read_text(encoding="utf-8")):
            posts.setdefault(post["id"], post)
    rows, seen_text = [], set()
    dropped = {"no text": 0, "not food delivery": 0, "repeat": 0}
    for post in sorted(posts.values(), key=lambda p: p.get("postedAt") or "", reverse=True):
        title, text = hide_personal_details(post["title"]), hide_personal_details(post.get("text"))
        key = re.sub(r"\W+", "", text.lower())[:200]
        if not text:
            dropped["no text"] += 1
        elif NOT_FOOD.search(title + " " + text):
            dropped["not food delivery"] += 1
        elif key in seen_text:
            dropped["repeat"] += 1
        else:
            seen_text.add(key)
            rows.append({"id": post["id"], "date": (post.get("postedAt") or "")[:10],
                         "subreddit": post["subreddit"], "title": title, "text": text,
                         "cut_off": "yes" if text.endswith("…") else "no", "link": post["url"]})
    if not rows:
        raise SystemExit("No posts found. Run src/collect.py first.")
    write_csv(PRIVATE / "clean_posts.csv", rows)
    print(f"{len(posts)} different posts, kept {len(rows)}, dropped {dropped}")


if __name__ == "__main__":
    main()
