#!/usr/bin/env python3
"""Reproduce the Bailigong APK's startup fallback hostnames offline."""

import argparse
from datetime import date
from hashlib import md5
from string import ascii_uppercase

DEFAULT_SEED = "百丽宫"  # Bailigong


def parse_date(value):
    try:
        parsed = date.fromisoformat(value)
        if parsed.isoformat() == value:
            return parsed
    except ValueError:
        pass
    raise argparse.ArgumentTypeError("expected YYYY-MM-DD")


def domains(day, seed=DEFAULT_SEED):
    for letter in ascii_uppercase:
        material = f"{day.year:04d}{letter}{seed}".encode("utf-8")
        yield md5(material).hexdigest()[:10] + ".xyz"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("-d", "--date", type=parse_date, default=date.today())
    parser.add_argument("-s", "--seed", default=DEFAULT_SEED)
    args = parser.parse_args()
    for domain in domains(args.date, args.seed):
        print(domain)


if __name__ == "__main__":
    main()
