"""Istraživanje teme preko Perplexity Agent API-ja. Plaćen poziv.

Upotreba: python tools/research_perplexity.py "tema" [--slug ime] [--force]
"""
import argparse
from datetime import date

import requests

from common import env, fail, slugify, work_dir, write_json

URL = "https://api.perplexity.ai/v1/agent"


def parse(data):
    """Vraća (odgovor, izvori) iz odgovora API-ja."""
    texts, sources, seen = [], [], set()
    for item in data.get("output") or []:
        if item.get("type") == "message":
            texts += [p.get("text", "") for p in item.get("content") or [] if p.get("type") == "output_text"]
        elif item.get("type") == "search_results":
            for r in item.get("results") or []:
                url = r.get("url", "")
                if url.startswith("http") and url not in seen:
                    seen.add(url)
                    sources.append({k: r.get(k) for k in ("id", "url", "title", "date", "snippet")})
    return "\n".join(texts).strip(), sources


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("topic")
    parser.add_argument("--slug")
    parser.add_argument("--force", action="store_true", help="ponovi plaćeno istraživanje")
    args = parser.parse_args()

    slug = args.slug or f"{date.today().isoformat()}-{slugify(args.topic)}"[:60].strip("-")
    out = work_dir(slug) / "research.json"
    if out.exists() and not args.force:
        print(f"Istraživanje već postoji, ne plaćam ponovo.\nslug: {slug}\nfajl: {out}")
        return

    response = requests.post(
        URL,
        headers={"Authorization": f"Bearer {env('PERPLEXITY_API_KEY')}"},
        json={
            "input": args.topic,
            "instructions": (
                f"Today is {date.today().isoformat()}. Search for current, reliable sources before answering. "
                "Give key facts, numbers with dates, and recent developments. Cite sources with [n] markers."
            ),
            "effort": "medium",
            "tools": [{"type": "web_search"}],
        },
        timeout=300,
    )
    if not response.ok:
        fail(f"Perplexity HTTP {response.status_code}: {response.text[:500]}")

    data = response.json()
    # Sirov odgovor čuvamo pre parsiranja: plaćen poziv se ne sme izgubiti
    raw = out.with_name("research_raw.json")
    write_json(raw, data)
    print(f"status: {data.get('status')}\nsirov odgovor: {raw}", flush=True)
    answer, sources = parse(data)
    if not answer or not sources:
        fail(f"prazan odgovor ili bez izvora (status: {data.get('status')}, izvora: {len(sources)})")

    write_json(out, {"topic": args.topic, "answer": answer, "sources": sources})
    cost = ((data.get("usage") or {}).get("cost") or {}).get("total_cost")
    print(f"slug: {slug}\nfajl: {out}\nizvora: {len(sources)}\ncena (USD): {cost}")


if __name__ == "__main__":
    main()
