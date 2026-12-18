import argparse

DEFAULT_SEED = "azertyuiopqsdfghjklmwxcvbn123456789"


def domains(seed: str):
    """Yield the original label, then each one-character substitution."""
    yield seed + ".com"
    for index, original in enumerate(seed):
        for replacement in seed:
            if replacement != original:
                yield seed[:index] + replacement + seed[index + 1:] + ".com"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("-s", "--seed", default=DEFAULT_SEED,
                        help="base label and replacement alphabet")
    args = parser.parse_args()
    for domain in domains(args.seed):
        print(domain)


if __name__ == "__main__":
    main()
