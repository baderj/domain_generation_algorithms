#!/usr/bin/env python3
"""Enumerate the 100 Chihi lib_autorun candidates for one seed, offline."""

import argparse
import string

ALPHABET = string.digits + string.ascii_lowercase
DEFAULT_SEED = "e1944fa207"
DOMAIN_COUNT = 100


def encode_base36(value: int, width: int) -> str:
    digits = []
    while value:
        value, digit = divmod(value, len(ALPHABET))
        digits.append(ALPHABET[digit])
    return "".join(reversed(digits)).zfill(width)


def domains(seed: str):
    """Yield candidates in index order for a lowercase base-36 seed."""
    if not seed or any(char not in ALPHABET for char in seed):
        raise ValueError("seed must contain only lowercase ASCII letters and digits")
    base = int(seed, 36)
    multiplier = ord(seed[0]) + 1
    for index in range(DOMAIN_COUNT):
        offset = index * index * multiplier
        yield encode_base36(base + offset, len(seed)) + ".cc"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("-s", "--seed", default=DEFAULT_SEED,
                        help="lowercase base-36 seed (default: %(default)s)")
    args = parser.parse_args()
    try:
        for domain in domains(args.seed):
            print(domain)
    except ValueError as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
