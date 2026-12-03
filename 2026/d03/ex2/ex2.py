#!/usr/bin/env python

import itertools
import sys
from collections.abc import Iterator
from typing import NamedTuple


class Point(NamedTuple):
    x: int
    y: int


def solve(input: str) -> int:
    def parse(input: str) -> set[Point]:
        return {
            Point(x, y)
            for x, line in enumerate(input.splitlines())
            for y, c in enumerate(line)
            if c == "#"
        }

    def count_squares(trees: set[Point]) -> int:
        def candidates() -> Iterator[set[Point]]:
            # For each pair
            for p1, p2 in itertools.permutations(trees, 2):
                # Only keep top/left edges
                if not p1 < p2:
                    continue
                dx, dy = p2.x - p1.x, p2.y - p1.y
                # Compute the other two corners
                yield {p1, p2, Point(p1.x - dy, p1.y + dx), Point(p2.x - dy, p2.y + dx)}

        return sum(c <= trees for c in candidates()) // 2  # Double counting

    trees = parse(input)
    return count_squares(trees)


def main() -> None:
    input = sys.stdin.read()
    print(solve(input))


if __name__ == "__main__":
    main()
