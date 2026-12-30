# Automatski newsletter

Zadaš temu, a na mejl stigne gotov newsletter na srpskom (latinica): istražen, napisan, sa slikama i zaglavljem u stilu teme.

## Kako radi

Projekat koristi WAT okvir: radni tok (`workflows/`), agent (Claude Code) i alati (`tools/`).

1. Istraživanje teme (Tavily).
2. Agent piše tekst i bira izgled prema temi.
3. Zaglavlje pravi Canva (preko konektora), a slike Nano Banana (kie.ai).
4. Alat pravi HTML.
5. Mejl se šalje preko Gmaila.

## Podešavanje

1. `pip install -r requirements.txt`
2. Napravi fajl `.env`:

```
TAVILY_API_KEY=
KIE_API_KEY=
GMAIL_ADDRESS=
GMAIL_APP_PASSWORD=
NEWSLETTER_TO=
```

`GMAIL_APP_PASSWORD` je Google app password (traži verifikaciju u dva koraka). Fajl `.env` se ne šalje na GitHub.

3. Po želji poveži Canva konektor u Claude aplikaciji.

## Upotreba

Otvori projekat u Claude Code i napiši, na primer: „Napravi newsletter o receptima za novogodišnju žurku“. Koraci i pravila su u [workflows/newsletter.md](workflows/newsletter.md).

## Alati

| Fajl | Šta radi | Trošak |
|---|---|---|
| `tools/research_tavily.py` | istraživanje teme | 2 Tavily kredita |
| `tools/generate_image_kie.py` | jedna slika | kie.ai krediti |
| `tools/render_newsletter.py` | `content.json` i slike u HTML | besplatno |
| `tools/send_gmail.py` | slanje mejla | besplatno |
| `tools/research_perplexity.py` | stari alat, nije u upotrebi | plaćeno |
