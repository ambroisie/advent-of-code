#!/usr/bin/env python

import sys

COLORS = "roygbv"


def solve(input: str) -> int:
    def next_step(index: int, dest: int) -> int:
        assert dest < len(COLORS)
        delta = dest - (index % len(COLORS))
        if delta <= 0:
            return len(COLORS) + delta
        else:
            return delta

    def run(program: str) -> int:
        index = 0
        for c in program:
            index += next_step(index, COLORS.index(c))
        return index

    return run(input.strip())


def main() -> None:
    input = sys.stdin.read()
    print(solve(input))


if __name__ == "__main__":
    main()
