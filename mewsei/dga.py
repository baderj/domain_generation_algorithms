#!/usr/bin/env python3
"""Reproduce the offline fallback hostname sequence in stage-0.bin."""

import argparse
from collections.abc import Iterator

VOWELS = "aeiou"
CONSONANTS = "bcdfghklmnpqrstvwx"
SUFFIX = ".no-ip.org"
CANDIDATE_COUNT = 128


def rand_stream(seed: int) -> Iterator[int]:
    state = seed & 0xFFFFFFFF
    while True:
        state = (214013 * state + 2531011) & 0xFFFFFFFF
        yield (state >> 16) & 0x7FFF


def domains(seed: int = 42) -> Iterator[str]:
    random_values = rand_stream(seed)
    for _ in range(CANDIDATE_COUNT):
        length = 8 + next(random_values) % 8
        label = []
        for start in range(0, length, 2):
            alphabets = (VOWELS, CONSONANTS)
            if next(random_values) & 0x100:
                alphabets = (CONSONANTS, VOWELS)
            for alphabet in alphabets[:min(2, length - start)]:
                label.append(alphabet[next(random_values) % len(alphabet)])
        yield "".join(label) + SUFFIX


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("-s", "--seed", type=int, default=42,
                        help="initial PRNG seed (default: 42)")
    args = parser.parse_args()
    for domain in domains(args.seed):
        print(domain)


if __name__ == "__main__":
    main()
