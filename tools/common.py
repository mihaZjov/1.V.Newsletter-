"""Zajedničke funkcije za alate: putanje, .env, JSON, UTF-8 izlaz."""
import json
import os
import re
import sys
import unicodedata
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent
TMP = ROOT / ".tmp"

for stream in (sys.stdout, sys.stderr):
    stream.reconfigure(encoding="utf-8")
load_dotenv(ROOT / ".env", encoding="utf-8-sig")


def fail(message):
    sys.exit(f"GREŠKA: {message}")


def env(name):
    value = os.getenv(name, "").strip()
    if not value:
        fail(f"{name} nije upisan u .env")
    return value


def slugify(text):
    text = text.lower().replace("đ", "dj")
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", text).strip("-")[:60] or "tema"


def work_dir(slug):
    if slug != slugify(slug):
        fail(f"neispravan slug: {slug}")
    path = TMP / slug
    path.mkdir(parents=True, exist_ok=True)
    return path


def read_json(path, default=None):
    if not path.exists():
        if default is not None:
            return default
        fail(f"nema fajla {path}")
    return json.loads(path.read_text(encoding="utf-8-sig"))


def write_json(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
