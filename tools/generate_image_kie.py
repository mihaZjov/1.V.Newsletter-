"""Infografika preko kie.ai (Nano Banana 2). Plaćen poziv, najviše 2 pokušaja po slici.

Upotreba: python tools/generate_image_kie.py --slug ime --name img1 [--force]
Prompt se čita iz .tmp/<slug>/content.json (images[].prompt).
"""
import argparse
import io
import json
import time

import requests
from PIL import Image

from common import env, fail, read_json, work_dir, write_json

BASE = "https://api.kie.ai/api/v1/jobs"
MODEL = "nano-banana-2"
MAX_ATTEMPTS = 2
TIMEOUT_SECONDS = 240


def api(method, url, **kwargs):
    response = requests.request(
        method, url, headers={"Authorization": f"Bearer {env('KIE_API_KEY')}"}, timeout=60, **kwargs
    )
    try:
        body = response.json()
    except ValueError:
        fail(f"kie.ai HTTP {response.status_code}: {response.text[:300]}")
    # kie.ai vraća greške i uz HTTP 200, u polju "code"
    if body.get("code") != 200:
        fail(f"kie.ai code {body.get('code')}: {body.get('msg')}")
    return body["data"]


def result_url(data):
    return json.loads(data["resultJson"])["resultUrls"][0]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--slug", required=True)
    parser.add_argument("--name", required=True)
    parser.add_argument("--force", action="store_true", help="dozvoli pokušaj preko budžeta")
    args = parser.parse_args()

    folder = work_dir(args.slug)
    content = read_json(folder / "content.json")
    spec = next((i for i in content.get("images", []) if i.get("name") == args.name), None)
    if not spec or not spec.get("prompt"):
        fail(f"u content.json nema slike '{args.name}' sa promptom")

    # Jedan fajl stanja po slici, da se paralelna pokretanja ne pregaze
    state_file = folder / f"{args.name}.state.json"
    entry = read_json(state_file, {"attempts": 0, "pending": None})

    # Zadatak koji je već plaćen a nije preuzet nastavljamo, ne pravimo novi
    task_id = entry["pending"]
    if not task_id:
        if entry["attempts"] >= MAX_ATTEMPTS and not args.force:
            fail(f"potrošena su {MAX_ATTEMPTS} pokušaja za {args.name}; pitaj korisnika")
        task_id = api("POST", f"{BASE}/createTask", json={
            "model": MODEL,
            "input": {"prompt": spec["prompt"], "aspect_ratio": "16:9",
                      "resolution": "1K", "output_format": "png"},
        })["taskId"]
        entry.update(attempts=entry["attempts"] + 1, pending=task_id)
        write_json(state_file, entry)

    deadline = time.time() + TIMEOUT_SECONDS
    while True:
        data = api("GET", f"{BASE}/recordInfo", params={"taskId": task_id})
        if data.get("state") == "success":
            break
        if data.get("state") == "fail":
            entry["pending"] = None
            write_json(state_file, entry)
            fail(f"generisanje nije uspelo: {data.get('failCode')} {data.get('failMsg')}")
        if time.time() > deadline:
            fail(f"isteklo {TIMEOUT_SECONDS}s; pokreni ponovo, nastaviće isti zadatak bez nove naplate")
        time.sleep(5)

    download = requests.get(result_url(data), timeout=120)
    download.raise_for_status()
    out = folder / f"{args.name}.png"
    Image.open(io.BytesIO(download.content)).save(out)
    entry["pending"] = None
    write_json(state_file, entry)
    # Nova slika poništava staru proveru. content.json čitamo ponovo da ne pregazimo izmene
    content = read_json(folder / "content.json")
    for item in content.get("images", []):
        if item.get("name") == args.name:
            item.pop("ok", None)
    write_json(folder / "content.json", content)
    print(f"slika: {out}\npokušaj: {entry['attempts']}/{MAX_ATTEMPTS}")


if __name__ == "__main__":
    main()
