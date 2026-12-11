import argparse

SUFFIX = "mgxsfm.com"      # supplied by the C2 in the command message
ALPHABET_SIZE = 26         # argument of bounded_prefix_random_value
PREFIX_LENGTH = 6          # six calls per hostname
THREADS = 10               # worker-count field of the observed command
MASK32 = 0xFFFFFFFF


def letter_index(first_value, second_value, alphabet_size=ALPHABET_SIZE):
    """bounded_prefix_random_value: 32-bit multiply, unsigned remainder."""
    return ((first_value * (second_value + 3)) & MASK32) % alphabet_size


def msvcrt_rand(state):
    """msvcrt rand(): returns (value, new_state)."""
    state = (state * 214013 + 2531011) & MASK32
    return (state >> 16) & 0x7FFF, state


def prefix_from_indices(indices):
    return "".join(chr(ord("a") + i) for i in indices)


def worker_names(suffix, seed, start_tick, tick_step, count):
    """Names produced by one worker thread under the model."""
    state, tick = seed & MASK32, start_tick
    for _ in range(count):
        indices = []
        for _ in range(PREFIX_LENGTH):
            value, state = msvcrt_rand(state)
            indices.append(letter_index(tick, value))
        yield prefix_from_indices(indices) + suffix
        tick += tick_step


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("-s", "--seed", type=lambda x: int(x, 0), default=1,
                    help="per-thread rand() start state (msvcrt default: 1)")
    ap.add_argument("--suffix", default=SUFFIX,
                    help="suffix supplied by the C2 (observed: mgxsfm.com)")
    ap.add_argument("--count", type=int, default=5,
                    help="names to print per thread (the malware runs for the "
                         "command's minute count)")
    ap.add_argument("--tick", type=int, default=175000,
                    help="illustrative start tick in ms")
    ap.add_argument("--tick-step", type=int, default=16,
                    help="ms added between a worker's names")
    args = ap.parse_args()

    for name in worker_names(args.suffix, args.seed, args.tick,
                              args.tick_step, args.count):
        print(name)

if __name__ == "__main__":
    main()
