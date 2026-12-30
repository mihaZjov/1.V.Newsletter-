"""content.json + slike -> newsletter.html i email.json. Besplatno.

Upotreba: python tools/render_newsletter.py --slug ime
Slika ulazi u mejl samo ako u content.json ima "ok": true; "skip": true je izostavlja.
"""
import argparse
from html import escape
from pathlib import Path
from string import Template
import re

from PIL import Image

from common import fail, read_json, work_dir, write_json

TEMPLATE = Path(__file__).with_name("newsletter_template.html")
MAX_HTML_BYTES = 100_000
IMAGE_WIDTH = 1072  # 2x prikazana širina (536 px)
FONTS = {"sans": "Arial,Helvetica,sans-serif", "serif": "Georgia,'Times New Roman',serif"}
DEFAULT_THEME = {"background": "#f2f4f7", "card": "#ffffff", "text": "#1f2933", "muted": "#52606d",
                 "accent": "#1f2933", "link": "#1d6fd6", "font": "sans", "emoji": "", "label": ""}


def read_theme(spec):
    unknown = set(spec) - set(DEFAULT_THEME)
    if unknown:
        fail(f"nepoznata polja u theme: {sorted(unknown)}")
    theme = {**DEFAULT_THEME, **spec}
    for key in ("background", "card", "text", "muted", "accent", "link"):
        if not re.fullmatch(r"#[0-9a-fA-F]{6}", theme[key]):
            fail(f"theme.{key} mora biti boja oblika #rrggbb")
    if theme["font"] not in FONTS:
        fail(f"theme.font mora biti jedno od: {', '.join(FONTS)}")
    theme["font"] = FONTS[theme["font"]]
    return theme


def hero_html(image):
    """Gotova slika zaglavlja (npr. iz Canve) preko cele širine, umesto trake."""
    return (f'<tr><td><img src="cid:{image["cid"]}" alt="{escape(image["alt"])}" width="600" '
            'style="display:block;width:100%;max-width:600px;height:auto;border-radius:8px 8px 0 0;"></td></tr>')


def add_decor(html, image, folder):
    """Ukrasna traka (girlanda) iznad i ispod kartice. Iseca se iz sredine slike."""
    source = Image.open(folder / f"{image['cid']}.png").convert("RGB")
    strip = source.width * 120 // 600
    top = max(0, (source.height - strip) // 2)
    source.crop((0, top, source.width, top + strip)).resize((1200, 240)).save(image["path"], quality=85)
    row = (f'<img src="cid:{image["cid"]}" alt="" width="600" '
           'style="display:block;width:100%;max-width:600px;height:auto;margin:0 auto;">')
    start = html.index('<table role="presentation" width="600"')
    end = html.rindex("</table>", 0, html.rindex("</td></tr>")) + len("</table>")
    return html[:start] + row + html[start:end] + row + html[end:]


def banner_html(theme):
    if not (theme["emoji"] or theme["label"]):
        return ""
    emoji = f'<div style="font-size:40px;line-height:1.2;">{escape(theme["emoji"])}</div>' if theme["emoji"] else ""
    return (f'<tr><td align="center" style="padding:20px 32px;background:{theme["accent"]};color:#ffffff;'
            f'border-radius:8px 8px 0 0;">{emoji}<div style="font-size:13px;font-weight:bold;letter-spacing:2px;">'
            f'{escape(theme["label"])}</div></td></tr>')


def prepare_images(folder, specs):
    ready = {}
    for spec in specs:
        name = spec.get("name")
        if spec.get("skip"):
            continue
        source = folder / f"{name}.png"
        if not source.exists():
            fail(f"nema slike {source} (ili stavi \"skip\": true)")
        if spec.get("ok") is not True:
            fail(f"slika {name} nije proverena: otvori je, pa stavi \"ok\": true ili \"skip\": true")
        image = Image.open(source).convert("RGB")
        image.thumbnail((IMAGE_WIDTH, IMAGE_WIDTH))
        target = folder / f"{name}_email.jpg"
        image.save(target, quality=85, optimize=True)
        ready[name] = {"cid": name, "path": str(target), "alt": spec.get("alt", ""),
                       "width": 320 if image.height > image.width else 536}
    return ready


def paragraph(text):
    return f'<p style="margin:0 0 14px;font-size:16px;line-height:1.6;">{escape(text)}</p>'


def section_html(section, images, accent):
    parts = [f'<h2 style="margin:0 0 12px;font-size:20px;line-height:1.3;color:{accent};">{escape(section["heading"])}</h2>']
    parts += [paragraph(p) for p in section["paragraphs"]]
    image = images.get(section.get("image"))
    if image:
        parts.append(
            f'<img src="cid:{image["cid"]}" alt="{escape(image["alt"])}" width="{image["width"]}" '
            f'style="display:block;margin:0 auto;width:100%;max-width:{image["width"]}px;height:auto;border-radius:6px;">'
        )
    return '<tr><td style="padding:16px 32px;">\n' + "\n".join(parts) + "\n</td></tr>"


def plain_text(content):
    blocks = [content["title"], content["intro"]]
    for section in content["sections"]:
        blocks += [section["heading"].upper(), *section["paragraphs"]]
    blocks.append("Izvori:\n" + "\n".join(f"- {s['title']}: {s['url']}" for s in content["sources"]))
    return "\n\n".join(blocks)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--slug", required=True)
    folder = work_dir(parser.parse_args().slug)
    # Ako ovaj render ne uspe, stara verzija ne sme ostati spremna za slanje
    (folder / "email.json").unlink(missing_ok=True)
    content = read_json(folder / "content.json")

    for key in ("title", "intro", "sections", "sources"):
        if not content.get(key):
            fail(f"content.json nema polje '{key}'")

    # Linkovi smeju da budu samo oni koje je istraživanje stvarno vratilo
    known = {s["url"] for s in read_json(folder / "research.json")["sources"]}
    unknown = [s["url"] for s in content["sources"] if s["url"] not in known]
    if unknown:
        fail(f"izvori kojih nema u research.json: {unknown}")

    specs = content.get("images", [])
    names = {s.get("name") for s in specs}
    used = {s["image"] for s in content["sections"] if s.get("image")}
    hero = content.get("hero")
    if hero:
        used.add(hero)
    decor = content.get("decor")
    if decor:
        used.add(decor)
    if names != used:
        fail(f"images i sections.image se ne slažu: {sorted(names)} / {sorted(used)}")
    images = prepare_images(folder, specs)

    theme = read_theme(content.get("theme", {}))

    html = Template(TEMPLATE.read_text(encoding="utf-8")).substitute(
        **{k: theme[k] for k in ("background", "card", "text", "muted", "accent", "font")},
        banner=hero_html(images[hero]) if hero in images else banner_html(theme),
        title=escape(content["title"]),
        preheader=escape(content.get("preheader", "")),
        intro=escape(content["intro"]),
        sections="\n".join(section_html(s, images, theme["accent"]) for s in content["sections"]),
        sources="\n".join(
            f'<li><a href="{escape(s["url"])}" style="color:{theme["link"]};">{escape(s["title"])}</a></li>'
            for s in content["sources"]
        ),
    )
    if decor in images:
        html = add_decor(html, images[decor], folder)
    size = len(html.encode("utf-8"))
    if size > MAX_HTML_BYTES:
        fail(f"HTML je {size} bajtova; Gmail skraćuje preko ~100 KB")

    out = folder / "newsletter.html"
    out.write_text(html, encoding="utf-8")
    write_json(folder / "email.json", {
        "subject": content["title"],
        "html_file": str(out),
        "text": plain_text(content),
        "images": [{"cid": i["cid"], "path": i["path"]} for i in images.values()],
    })
    print(f"html: {out} ({size} B)\nslika u mejlu: {len(images)}")


if __name__ == "__main__":
    main()
