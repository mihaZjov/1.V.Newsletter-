# Radni tok: newsletter

## Cilj
Od teme koju zadaš napraviti newsletter na srpskom (latinica, ekavica) sa 2 infografike i poslati ga na `NEWSLETTER_TO`. Slanje je automatsko, bez pregleda korisnika.

## Ulaz
- Tema (obavezno).
- U `.env`: `TAVILY_API_KEY`, `KIE_API_KEY`, `GMAIL_ADDRESS`, `GMAIL_APP_PASSWORD`, `NEWSLETTER_TO`.
- Zavisnosti: `pip install -r requirements.txt`.

## Koraci
1. **Istraživanje** (Tavily, 2 od 1000 besplatnih kredita mesečno): `python tools/research_tavily.py "tema"`. Zapamti ispisani `slug`.
2. **Tekst**: pročitaj `.tmp/<slug>/research.json` i napiši `.tmp/<slug>/content.json` (format dole). 500 do 800 reči, jednostavan i informativan ton, samo činjenice iz istraživanja (oslanjaj se na `snippet` izvora; `answer` je samo sažetak koji treba proveriti). Ako istraživanje ne pokriva temu, stani i javi.
   - **Izgled:** iz zahteva prepoznaj temu i povod (npr. recepti + Nova godina, berza + finansije) i upiši `theme` u `content.json`. Bez pitanja korisnika. Stil u promptovima za slike uskladi sa tim bojama.
   - **Canva zaglavlje** (automatski, bez ručnih koraka): `create-design` (format "Email Header", brief sa stilom teme i tačnim srpskim naslovom), sačekaj posao, proveri sličicu preko `read-design` (kvačice), pa `export-design` PNG i sačuvaj kao `.tmp/<slug>/hero.png`. U `content.json` dodaj `"hero": "hero"` i stavku `{"name": "hero", "alt": "...", "ok": true}` u `images`. Ako Canva nije dostupna, ostaje traka iz `theme`.
3. **Infografike** (plaćeno): `python tools/generate_image_kie.py --slug <slug> --name img1`, pa isto za `img2`. Pokreći jednu po jednu i ne menjaj `content.json` dok alat radi. Ako alat za istraživanje padne posle poziva, popravi parser nad `research_raw.json`, bez novog poziva.
4. **Provera slika** (obavezno): otvori svaki `.png`. Proveri č, ć, š, ž, đ, brojeve i da nema izmišljenog teksta. Ako valja, upiši `"ok": true` toj slici u `content.json`.
5. **HTML**: `python tools/render_newsletter.py --slug <slug>`.
6. **Slanje**: `python tools/send_gmail.py --slug <slug>`.
7. Javi korisniku naslov, broj slika i šta je eventualno izostavljeno.

## Format content.json
```json
{
  "title": "Naslov (ujedno naslov mejla)",
  "preheader": "Kratak pregled koji se vidi u inboxu",
  "intro": "Uvodni pasus.",
  "sections": [
    {"heading": "Podnaslov", "paragraphs": ["Pasus."], "image": "img1"}
  ],
  "images": [
    {"name": "img1", "alt": "Opis slike", "prompt": "..."}
  ],
  "sources": [{"title": "Naziv", "url": "tačno kao u research.json"}]
}
```

Opciono polje `theme` (izostavljena polja ostaju podrazumevana):
```json
{"background": "#0b1d3a", "card": "#fffaf0", "text": "#1f2933", "muted": "#52606d",
 "accent": "#8b1e3f", "link": "#8b1e3f", "font": "serif", "emoji": "🥂", "label": "NOVOGODIŠNJI RECEPTI"}
```
`font` je `sans` ili `serif`. Traka na vrhu (boja `accent`, beli tekst) pojavljuje se ako ima `emoji` ili `label`, pa `accent` mora biti tamniji. `text` mora da bude čitljiv na `card`.

- `"decor": "decor"` (uz stavku u `images` sa promptom): vodoravna girlanda iznad i ispod kartice. Šaru kao pozadinu sa strane Gmail ne prikazuje pouzdano.
- Instagram: traži reCAPTCHA, a nju rešava korisnik. Objave se čitaju u prijavljenom Chrome-u; slika objave je `og:image`.

## Promptovi za slike
- Na engleskom, a natpisi na srpskom navedeni doslovno pod navodnicima.
- Malo teksta: naslov i najviše 3 do 4 kratke oznake. Detalji idu u mejl.
- Stil: "clean flat infographic, light background, high contrast, legible sans-serif, Serbian Latin text with exact diacritics".

## Granični slučajevi
- **Budžet po newsletteru:** 1 istraživanje, 2 slike, najviše 1 ponovni pokušaj po slici. Za sve preko toga (uključujući `--force`) pitaj korisnika.
- **Slika ne valja posle 2 pokušaja:** `"skip": true`, pošalji bez nje i javi.
- **Istek vremena kod slike:** pokreni istu komandu ponovo; nastavlja već plaćen zadatak.
- **Istraživanje ili HTML ne uspe:** ne šalji.
- **Mejl je već poslat:** alat odbija; ponovo samo na izričit zahtev.

## Naučeno
- Canva konektor ne pretražuje javne šablone; `create-design` generiše dizajn po opisu. Izvoz odmah posle generisanja može da vrati "Not allowed to access design": pozovi `read-design`, pa ponovi izvoz.
- Perplexity API nema besplatan paket, pa istraživanje ide preko Tavily-ja (besplatno, bez kartice).
- kie.ai vraća greške i uz HTTP 200 (polje `code`). Generisane fajlove čuva 14 dana, pa se slika preuzima odmah.
- Gmail ne prikazuje `data:` slike; koriste se CID prilozi.
- Tavily za teme „danas“ vraća i godinama stare članke, a `answer` meša periode. Proveri datume i ključne brojke na izvoru; dodatne izvore upiši u `sources` u `research.json`, inače `render` odbija.
- Infografike sa 4 kartice sa velikim brojevima (bez grafikona i kazaljki) uspele su iz prvog pokušaja; jedna slika od 1K troši 8 kie.ai kredita.
- Slike mesta sa interneta (na zahtev): `og:image` sa stranice događaja, pretvori u PNG, pogledaj ga i navedi izvor u tekstu. Za lokalne događaje proveri godinu: pretraga vraća i prošlogodišnje najave.
