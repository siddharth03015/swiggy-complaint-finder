"""Shared helpers: folders, settings from .env, web requests and CSV files."""
import csv
import json
import os
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "private" / "raw"          # full Reddit text: never published
PRIVATE = ROOT / "private"
DATA = ROOT / "data"                    # links and our own summaries: safe to publish


def setting(name, default=None):
    if os.environ.get(name):
        return os.environ[name]
    env = ROOT / ".env"
    if env.exists():
        for line in env.read_text(encoding="utf-8-sig").splitlines():
            key, _, value = line.partition("=")
            if key.strip() == name and value.strip():
                return value.strip().strip("\"'")
    if default is not None:
        return default
    raise SystemExit(f"Add {name} to your .env file first.")


def _send(request):
    try:
        with urllib.request.urlopen(request, timeout=120) as reply:
            status, text = reply.status, reply.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as error:
        status, text = error.code, error.read().decode("utf-8", "replace")
    except (urllib.error.URLError, TimeoutError) as error:
        raise SystemExit(f"Could not connect: {error}")
    try:
        return status, json.loads(text)
    except json.JSONDecodeError:
        return status, {"message": text[:300]}


def post_json(url, body, headers):
    return _send(urllib.request.Request(url, json.dumps(body).encode(), {
        "Content-Type": "application/json", "User-Agent": "swiggy-complaint-finder/1.0", **headers}))


def get_json(url, headers):
    return _send(urllib.request.Request(url, headers={"User-Agent": "swiggy-complaint-finder/1.0", **headers}))


def read_csv(path):
    with open(path, newline="", encoding="utf-8-sig") as file:
        return list(csv.DictReader(file))


def write_csv(path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8-sig") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
