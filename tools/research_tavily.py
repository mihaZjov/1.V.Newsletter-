"""Istraživanje teme preko Tavily Search API-ja. Troši 2 kredita (advanced pretraga).

Upotreba: python tools/research_tavily.py "tema" [--slug ime] [--force]
"""
import argparse
from datetime import date

import requests

from common import env, fail, slugify, work_dir, write_json

URL = "https://api.tavily.com/search"


def parse(data):
    """Vraća (odgovor, izvori) iz odgovora API-ja."""
    sources, seen = [], set()
    for r in data.get("results") or []:
        url = r.get("url") or ""
        if url.startswith("http") and url not in seen:
            seen.add(url)
            sources.append({"url": url, "title": r.get("title"), "snippet": r.get("content"),
                            "date": r.get("published_date")})
    return (data.get("answer") or "").strip(), sources


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("topic")
    parser.add_argument("--slug")
    parser.add_argument("--force", action="store_true", help="ponovi istraživanje i potroši kredite")
    args = parser.parse_args()

    slug = args.slug or f"{date.today().isoformat()}-{slugify(args.topic)}"[:60].strip("-")
    out = work_dir(slug) / "research.json"
    if out.exists() and not args.force:
        print(f"Istraživanje već postoji, ne trošim kredite.\nslug: {slug}\nfajl: {out}")
        return

    response = requests.post(
        URL,
        headers={"Authorization": f"Bearer {env('TAVILY_API_KEY')}"},
        json={"query": args.topic, "search_depth": "advanced", "max_results": 10, "include_answer": "advanced"},
        timeout=120,
    )
    if not response.ok:
        fail(f"Tavily HTTP {response.status_code}: {response.text[:500]}")

    data = response.json()
    # Sirov odgovor čuvamo pre parsiranja: potrošen kredit se ne sme izgubiti
    raw = out.with_name("research_raw.json")
    write_json(raw, data)
    print(f"sirov odgovor: {raw}", flush=True)
    answer, sources = parse(data)
    if not sources:
        fail("pretraga nije vratila nijedan izvor")

    write_json(out, {"topic": args.topic, "answer": answer, "sources": sources})
    print(f"slug: {slug}\nfajl: {out}\nizvora: {len(sources)}")


if __name__ == "__main__":
    main()
