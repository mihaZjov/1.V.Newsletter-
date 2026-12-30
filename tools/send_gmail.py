"""Šalje newsletter preko Gmail SMTP-a sa app password-om.

Upotreba: python tools/send_gmail.py --slug ime [--dry-run] [--force]
--dry-run samo pravi .tmp/<slug>/message.eml, ništa ne šalje.
"""
import argparse
import smtplib
from datetime import datetime
from email.message import EmailMessage
from pathlib import Path

from common import env, fail, read_json, work_dir, write_json


def build_message(data, sender, recipient):
    message = EmailMessage()
    message["Subject"] = data["subject"]
    message["From"] = sender
    message["To"] = recipient
    message.set_content(data["text"])
    message.add_alternative(Path(data["html_file"]).read_text(encoding="utf-8"), subtype="html")
    html_part = message.get_payload()[1]
    for image in data["images"]:
        path = Path(image["path"])
        html_part.add_related(
            path.read_bytes(), maintype="image", subtype="jpeg",
            cid=f"<{image['cid']}>", filename=path.name, disposition="inline",
        )
    return message


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--slug", required=True)
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--force", action="store_true", help="pošalji ponovo")
    args = parser.parse_args()

    folder = work_dir(args.slug)
    data = read_json(folder / "email.json")

    if args.dry_run:
        out = folder / "message.eml"
        out.write_bytes(bytes(build_message(data, "proba@example.com", "proba@example.com")))
        print(f"proba, ništa nije poslato: {out}")
        return

    marker = folder / "sent.json"
    if marker.exists() and not args.force:
        fail(f"već poslato ({read_json(marker)['sent_at']}); za ponovno slanje --force")

    address = env("GMAIL_ADDRESS")
    password = env("GMAIL_APP_PASSWORD").replace(" ", "")
    recipient = env("NEWSLETTER_TO")
    message = build_message(data, address, recipient)
    try:
        with smtplib.SMTP_SSL("smtp.gmail.com", 465, timeout=60) as smtp:
            smtp.login(address, password)
            smtp.send_message(message)
    except smtplib.SMTPAuthenticationError:
        fail("Gmail je odbio prijavu; proveri GMAIL_ADDRESS i GMAIL_APP_PASSWORD (app password, ne obična lozinka)")

    write_json(marker, {"sent_at": datetime.now().isoformat(timespec="seconds"), "to": recipient})
    print(f"poslato: {data['subject']} -> {recipient}")


if __name__ == "__main__":
    main()
