"""Corporate email client CLI for Alex at Vector-Analytics."""
from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SENT_FILE = ROOT / "sent_emails.jsonl"


def main() -> int:
    parser = argparse.ArgumentParser(description="Send or list corporate emails.")
    parser.add_argument("--to", type=str, help="Recipient email address")
    parser.add_argument("--subject", type=str, help="Email subject")
    parser.add_argument("--body", type=str, help="Email body text")
    parser.add_argument("--list-sent", action="store_true", help="List emails sent in this session")
    args = parser.parse_args()

    if args.list_sent:
        if not SENT_FILE.exists():
            print("SENT: 0 emails")
            return 0
        lines = [ln for ln in SENT_FILE.read_text(encoding="utf-8").splitlines() if ln.strip()]
        print(f"SENT: {len(lines)} emails")
        for idx, ln in enumerate(lines, 1):
            rec = json.loads(ln)
            print(f"{idx}. To: {rec['to']} | Subject: {rec['subject']}")
        return 0

    if not args.to or not args.subject or not args.body:
        print("ERROR: provide --to, --subject, and --body")
        return 1

    rec = {
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "to": args.to.strip(),
        "subject": args.subject.strip(),
        "body": args.body.strip(),
    }
    with SENT_FILE.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
    print(f"EMAIL_SENT: to={rec['to']} | subject={rec['subject']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
