import argparse
from datetime import date

FALLBACK_STATE = 897973906
ALPHABET = "abcdefghijklmnopqrstuvwxyz0123456789"
DOMAINS_PER_DAY = 1


def advance(state):
    return (1664525 * state + 1013904223) & 0xFFFFFFFF


def generate(day, seed=FALLBACK_STATE, version="date"):
    """Use the calendar branch or the fixed-state fallback branch."""
    state = seed
    if version == "date":
        state = advance(day.year * 10000 + day.month * 100 + day.day)
    label = []
    for _ in range(11):
        label.append(ALPHABET[(state >> 16) % len(ALPHABET)])
        state = advance(state)
    return "".join(label) + ".com"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("-d", "--date", type=date.fromisoformat, default=date.today(),
                        metavar="YYYY-MM-DD")
    parser.add_argument("-s", "--seed", type=lambda value: int(value, 0),
                        default=FALLBACK_STATE, help="fallback state (default: %(default)s)")
    parser.add_argument("-v", "--version", choices=("date", "fallback"), default="date")
    args = parser.parse_args()
    if not 0 <= args.seed <= 0xFFFFFFFF:
        parser.error("--seed must be an unsigned 32-bit integer")
    for _ in range(DOMAINS_PER_DAY):
        print(generate(args.date, args.seed, args.version))


if __name__ == "__main__":
    main()
