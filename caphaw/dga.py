import argparse

ALPHABET = "abcdefghijklmnopqrstuvwxyz0123456789"
MASK = 0x7FFF


def _scaled(state: int, bound: int) -> int:
    # The denominator is odd, so no scaled value lands exactly on a half.
    return (state * bound + MASK // 2) // MASK


def replay_label(state_after_length: int) -> str:
    """Replay a label from the state immediately after the length draw."""
    state = state_after_length & MASK
    length = 6 + _scaled(state, 12)
    label = []
    for _ in range(length):
        state = (214013 * state + 2531011) & MASK
        index = _scaled(state, len(ALPHABET))
        # Index 36 selects NUL. The sample appends an empty C string.
        label.append(ALPHABET[index:index + 1])
    return "".join(label)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "-s", "--seed", type=lambda value: int(value, 0), default=21247,
        help="effective PRNG state immediately after the length draw",
    )
    parser.add_argument("--base-domain", default="doks.cc")
    args = parser.parse_args()
    print(f"{replay_label(args.seed)}.{args.base_domain}")


if __name__ == "__main__":
    main()
