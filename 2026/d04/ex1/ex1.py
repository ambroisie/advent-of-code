#!/usr/bin/env python

import sys

JOKER = "?"


def solve(input: str) -> int:
    def count_instructions(barcode: str) -> int:
        for n in range(1, len(barcode) + 1):
            if any(len({c for c in barcode[i::n] if c != JOKER}) > 1 for i in range(n)):
                continue
            return n
        assert False  # Sanity check

    return sum(map(count_instructions, input.splitlines()))


def main() -> None:
    input = sys.stdin.read()
    print(solve(input))


if __name__ == "__main__":
    main()
