#!/usr/bin/env python3
import argparse
import os

DEFAULT_SEED = "1866 was marked by"
DEFAULT_CORPUS = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                              "corpus", "2488-h_wayback_20211128135109.htm")
LABEL_LEN = 35
TICKS_PER_SECOND = 64


def load_corpus(path):
    # HttpWebResponse + StreamReader(UTF-8).ReadToEnd(): CRLF kept verbatim.
    with open(path, "rb") as f:
        return f.read().decode("utf-8")


def tick_ms(phase, tick):
    return ((phase + 125 * tick) // 8) % 1000


def generate(corpus, anchor, second, phase, tick):
    n = len(corpus)
    k = 3 * second + 3
    pos = anchor
    label = []
    while len(label) < LABEL_LEN:
        pos += k
        if pos + k >= n:
            return None                       # IndexOutOfRange -> DGA returns null
        c = corpus[pos + k]
        if not c.isalpha():
            for _ in range(TICKS_PER_SECOND):  # spin until the clock yields a letter
                ms = tick_ms(phase, tick)
                if pos + 3 * ms + 3 < n and corpus[pos + 3 * ms + 3].isalpha():
                    k = 3 * ms + 3
                    c = corpus[pos + k]
                    break
                tick += 1
            else:
                return None
        label.append(c)
    return "".join(label) + ".com"


def main():
    ap = argparse.ArgumentParser(description="sample-0.bin Gutenberg-text DGA")
    ap.add_argument("-c", "--corpus", default=DEFAULT_CORPUS,
                    help="saved 2488-h.htm (default: 2021-11-28 Wayback copy)")
    ap.add_argument("-s", "--seed", default=DEFAULT_SEED,
                    help="anchor string searched in the corpus (default from sample)")
    ap.add_argument("--second", type=int, choices=range(60), metavar="0-59",
                    help="DateTime.Now.Second at generation (default: all)")
    ap.add_argument("--phase", type=int, choices=range(125), metavar="0-124",
                    help="timer phase (default: all; the observed run used 50-53)")
    ap.add_argument("--tick", type=int, choices=range(TICKS_PER_SECOND), metavar="0-63",
                    help="timer tick at first re-seed (default: all)")
    ap.add_argument("--count", action="store_true", help="only print the number of domains")
    args = ap.parse_args()

    corpus = load_corpus(args.corpus)
    anchor = corpus.find(args.seed)
    if anchor < 0:
        ap.error("seed string not found in corpus")

    seconds = range(60) if args.second is None else [args.second]
    ticks = range(TICKS_PER_SECOND) if args.tick is None else [args.tick]

    seen = []
    known = set()
    phases = range(125) if args.phase is None else [args.phase]
    for q in phases:
        for s in seconds:
            for t in ticks:
                d = generate(corpus, anchor, s, q, t)
                if d and d not in known:
                    known.add(d)
                    seen.append(d)
    if args.count:
        print(len(seen))
    else:
        for d in seen:
            print(d)


if __name__ == "__main__":
    main()
