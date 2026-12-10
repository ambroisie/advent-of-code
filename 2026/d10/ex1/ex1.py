#!/usr/bin/env python

import dataclasses
import math
import sys
from collections.abc import Iterator
from typing import NamedTuple, Self


class Point(NamedTuple):
    x: int
    y: int

    def neighbours(self) -> Iterator["Point"]:
        for dx, dy in (
            (-1, 0),
            (1, 0),
            (0, -1),
            (0, 1),
        ):
            yield Point(self.x + dx, self.y + dy)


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
        def shelter_one(start: Point, paths: set[Point], shelters: set[Point]) -> int:
            frontier = {start}
            dist = 0
            seen: set[Point] = set()
            while frontier:
                new_frontier: set[Point] = set()

                for p in frontier:
                    if p in shelters:
                        return dist
                    seen.add(p)
                    for n in p.neighbours():
                        if n in seen:
                            continue
                        if n not in paths:
                            continue
                        new_frontier.add(n)
                frontier = new_frontier
                dist += 1

            assert False  # Sanity check

        return sum(
            shelter_one(robot, region.paths, region.shelters) for robot in region.robots
        )

    regions = parse(input)
    return math.prod(shelter_instructions(region) for region in regions)


def main() -> None:
    input = sys.stdin.read()
    print(solve(input))


if __name__ == "__main__":
    main()
