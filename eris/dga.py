#!/usr/bin/env python3
"""Offline reference for the sample's two SHA-256 seed branches.

Example: -d 2021-09-07 hashes the date plus the default seed.
The digest starts with e47c56c8, so one candidate is e47c56c8.org.
"""

import argparse
import re
from datetime import date, datetime, timezone
from hashlib import sha256
from pathlib import Path

DEFAULT_SEED = "liyalem405.duckdns.org"
SUFFIXES = ("duckdns.org", "com", "net", "xyz", "org")
LABEL_WIDTH = 8


def parse_date(value: str) -> date:
    if re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", value):
        try:
            return date.fromisoformat(value)
        except ValueError:
            pass
    raise argparse.ArgumentTypeError("expected a valid UTC date in YYYY-MM-DD format")


def candidates(material: bytes):
    digest = sha256(material).hexdigest()
    for offset in range(0, len(digest), LABEL_WIDTH):
        label = digest[offset : offset + LABEL_WIDTH]
        for suffix in SUFFIXES:
            yield f"{label}.{suffix}"


def main():
    parser = argparse.ArgumentParser(
        description=__doc__,
    )
    parser.add_argument("-d", "--date", type=parse_date, help="UTC date, defaults to today in UTC")
    parser.add_argument("-s", "--seed", default=DEFAULT_SEED, help="Configured hostname seed")
    parser.add_argument(
        "-v", "--version", choices=("date", "response"), default="date",
        help="Seed branch to reproduce (default: date)",
    )
    parser.add_argument("--body", type=Path, help="Captured HTTP response body for the response branch")
    args = parser.parse_args()

    try:
        host = args.seed.encode("ascii")
    except UnicodeEncodeError:
        parser.error("--seed must be ASCII")

    if args.version == "date":
        if args.body is not None:
            parser.error("--body requires --version response")
        utc_date = args.date or datetime.now(timezone.utc).date()
        material = utc_date.isoformat().encode("ascii") + host
    else:
        if args.body is None:
            parser.error("--version response requires --body")
        if args.date is not None:
            parser.error("--date applies only to the date branch")
        try:
            material = host + args.body.read_bytes()
        except OSError as error:
            parser.error(str(error))

    print(*candidates(material), sep="\n")


if __name__ == "__main__":
    main()
