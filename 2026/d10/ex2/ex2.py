#!/usr/bin/env python

import dataclasses
import enum
import functools
import heapq
import math
import sys
from typing import NamedTuple, Self


class Point(NamedTuple):
    x: int
    y: int


class Direction(enum.Enum):
    UP = Point(-1, 0)
    DOWN = Point(1, 0)
    LEFT = Point(0, -1)
    RIGHT = Point(0, 1)

    def apply(self, p: Point) -> Point:
        dx, dy = self.value
        return Point(p.x + dx, p.y + dy)


@dataclasses.dataclass
class Region:
    paths: set[Point]
    robots: set[Point]
    shelters: set[Point]

    def __post_init__(self) -> None:
        assert self.robots <= self.paths
        assert self.shelters <= self.paths
        assert len(self.robots) == len(self.shelters)

    @classmethod
    def from_str(cls, input: str) -> Self:
        paths: set[Point] = set()
        robots: set[Point] = set()
        shelters: set[Point] = set()
        for x, line in enumerate(input.splitlines()):
            for y, c in enumerate(line):
                if c == "#":
                    continue
                p = Point(x, y)
                paths.add(p)
                if c == "@":
                    robots.add(p)
                if c == "S":
                    shelters.add(p)
        return cls(paths, robots, shelters)


def solve(input: str) -> int:
    def parse(input: str) -> list[Region]:
        return [Region.from_str(region) for region in input.split("\n\n")]

    def shelter_instructions(region: Region) -> int:
        @functools.cache
        def score_one(start: Point) -> int:
            frontier = {start}
            dist = 0
            seen: set[Point] = set()
            while frontier:
                new_frontier: set[Point] = set()

                for p in frontier:
                    if p in region.shelters:
                        return dist
                    seen.add(p)
                    for n in (dir.apply(p) for dir in Direction):
                        if n in seen:
                            continue
                        if n not in region.paths:
                            continue
                        new_frontier.add(n)
                frontier = new_frontier
                dist += 1
            assert False  # Sanity check

        def score(robots: tuple[Point, ...]) -> int:
            return max(score_one(r) for r in robots)

        def apply(dir: Direction, robots: tuple[Point, ...]) -> tuple[Point, ...]:
            candidates = (dir.apply(p) for p in robots)
            return tuple(
                new if new in region.paths else old
                for old, new in zip(robots, candidates)
            )

        start = tuple(region.robots)
        # Priority queue of (priority, distance, robots)
        queue = [(score(start), 0, start)]
        seen: set[tuple[Point, ...]] = set()

        while queue:
            _, dist, robots = heapq.heappop(queue)
            if robots in seen:
                continue
            if all(r in region.shelters for r in robots):
                return dist
            # We must have seen this state with a smaller distance before
            # First time encountering p at this level, must be the smallest distance to it
            seen.add(robots)
            for n in (apply(dir, robots) for dir in Direction):
                if n in seen:
                    continue
                heapq.heappush(queue, (dist + score(n), dist + 1, n))

        assert False  # Sanity check

    regions = parse(input)
    return math.prod(shelter_instructions(region) for region in regions)


def main() -> None:
    input = sys.stdin.read()
    print(solve(input))


if __name__ == "__main__":
    main()
