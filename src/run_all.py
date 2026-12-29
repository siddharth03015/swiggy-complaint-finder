"""Run the whole pipeline with your own API keys and open the result.

Run: python src/run_all.py   ->  live.html
It never changes the reviewed data in data/labels.csv or index.html.
Finished searches and labels are reused. For a completely fresh run, delete private/raw,
private/clean_posts.csv and private/label_progress.csv first.
"""
import webbrowser

import build_dashboard
import clean
import collect
import label
from common import DATA, ROOT, setting


def main():
    for name in ("MONID_API_KEY", "LLM_BASE_URL", "LLM_API_KEY", "LLM_MODEL"):
        setting(name)  # stop now if a key is missing
    print("1/4 Collecting Reddit posts")
    collect.main()
    print("2/4 Cleaning")
    clean.main()
    print("3/4 Labelling with AI")
    label.main()
    print("4/4 Building the dashboard")
    build_dashboard.main(DATA / "live_labels.csv", ROOT / "live.html")
    webbrowser.open((ROOT / "live.html").as_uri())


if __name__ == "__main__":
    main()
