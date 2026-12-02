#!/usr/bin/env python

import collections
import sys

COLORS = "roygbv"


def solve(input: str) -> int:
    def longest_sequence(input: str) -> int:
        counts = collections.Counter(input)
        index = 0
        while counts:
            current = index % len(COLORS)
            delta = 0
            while COLORS[current - delta] not in counts:
                delta += 1
            index += counts.pop(COLORS[current - delta]) * len(COLORS) - delta
        return index

    return longest_sequence(input.strip())


def main() -> None:
    input = sys.stdin.read()
    print(solve(input))


if __name__ == "__main__":
    main()
