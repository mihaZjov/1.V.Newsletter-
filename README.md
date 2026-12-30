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

Fajl `.env` se ne šalje na GitHub.

### Gde se dobijaju ključevi

| Polje | Kako | Link |
|---|---|---|
| `TAVILY_API_KEY` | napravi nalog i kopiraj ključ (besplatno 1.000 kredita mesečno) | [app.tavily.com](https://app.tavily.com) |
| `KIE_API_KEY` | napravi nalog i napravi ključ (slike se plaćaju kreditima) | [kie.ai/api-key](https://kie.ai/api-key) |
| `GMAIL_APP_PASSWORD` | prvo uključi [verifikaciju u dva koraka](https://myaccount.google.com/signinoptions/two-step-verification), pa napravi app password | [myaccount.google.com/apppasswords](https://myaccount.google.com/apppasswords) |
| `GMAIL_ADDRESS` | tvoja Gmail adresa sa koje se šalje | |
| `NEWSLETTER_TO` | adresa na koju stiže newsletter | |

3. Po želji poveži [Canva konektor](https://claude.com/connectors/canva) u Claude aplikaciji.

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
