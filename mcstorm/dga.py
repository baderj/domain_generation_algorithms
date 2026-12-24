import argparse
from collections.abc import Iterator

DEFAULT_SEED = 444  # Sum of the ASCII bytes in the decoded seed string "abc123".
ALPHABET = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ1234567890"
LABEL_LENGTH = 24
BATCH_SIZE = 100


def parse_seed(value: str) -> int:
    try:
        seed = int(value, 16 if value.lower().startswith("0x") else 10)
    except ValueError as exc:
        raise argparse.ArgumentTypeError("use a decimal or hexadecimal integer") from exc
    if not 0 <= seed <= 0xFFFFFFFF:
        raise argparse.ArgumentTypeError("seed must be an unsigned 32-bit integer")
    return seed


def generate_domains(seed: int = DEFAULT_SEED) -> Iterator[str]:
    state = seed
    for _ in range(BATCH_SIZE):
        label = []
        for _ in range(LABEL_LENGTH):
            state = ((0x2455 * state + 0xC091) & 0xFFFFFFFF) % 0x38F40
            label.append(ALPHABET[state % len(ALPHABET)])
        yield "".join(label) + ".top"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("-s", "--seed", type=parse_seed, default=DEFAULT_SEED,
                        help="initial unsigned 32-bit state (default: %(default)s)")
    args = parser.parse_args()
    for domain in generate_domains(args.seed):
        print(domain)


if __name__ == "__main__":
    main()
