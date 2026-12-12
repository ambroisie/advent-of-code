#!/usr/bin/env python

import enum
import functools
import heapq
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

    def __lt__(self, other: Self) -> bool:
        return self.value < other.value

    def apply(self, p: Point) -> Point:
        dx, dy = self.value
        return Point(p.x + dx, p.y + dy)


class Room(NamedTuple):
    recursive: dict[Point, str]
    mundane: set[Point]

    @classmethod
    def from_str(cls, input: str) -> Self:
        recursive, mundane = input.split("\n\n")
        return cls(
            {
                Point(x, y): c
                for x, line in enumerate(recursive.splitlines())
                for y, c in enumerate(line)
            },
            {
                Point(x, y)
                for x, line in enumerate(mundane.splitlines())
                for y, c in enumerate(line)
                if c == "."
            },
        )


type Schematic = dict[str, Room]


def solve(input: str) -> int:
    def parse_room(input: str) -> tuple[str, Room]:
        raw_name, rest = input.split(":\n\n")
        _, name, _ = raw_name.split('"')
        return name, Room.from_str(rest)

    def parse(input: str) -> Schematic:
        return {name: room for name, room in map(parse_room, input.split("\n\n\n"))}

    def deploy(schematic: Schematic) -> int:
        def cost(
            room: str, p: Point, heading: Direction, step: Direction, level: int
        ) -> int | None:
            # Base level, only check whether the cell is a valid path
            if level == 0:
                end = step.apply(p)
                return 0 if end in schematic[room].mundane else None
            # Otherwise compute the recursive cost
            return navigate(schematic[room].recursive[p], heading, step, level - 1)

        @functools.cache
        def navigate(
            room: str,
            heading: Direction,
            step: Direction,
            level: int,
        ) -> int | None:
            assert room in schematic  # Sanity check

            # Priority queue of (distance, point, heading)
            queue = [(0, POINT_AT_HEADING[heading], heading)]
            end = POINT_AT_BORDER[step]
            seen: set[tuple[Point, Direction]] = set()

            while queue:
                dist, p, heading = heapq.heappop(queue)
                if p == end:
                    # We're in the correct square
                    if level != 0:
                        # Account for the cost of navigating the room from our current
                        # heading to the final step
                        step_cost = cost(room, p, heading, step, level)
                    else:
                        # Nothing to do at level 0
                        step_cost = 0
                    assert step_cost is not None  # Sanity check
                    return dist + step_cost
                # We must have seen p at this heading with a smaller distance before
                if (p, heading) in seen:
                    continue
                # First time encountering p at this heading, must be the smallest distance to it
                seen.add((p, heading))
                # Add all neighbours to be visited
                for dir in Direction:
                    # Skip U-turns, which would be invalid
                    if all(h == -d for h, d in zip(heading.value, dir.value)):
                        continue
                    # Skip directions that lead out of the maze
                    if dir.apply(p) not in schematic[room].recursive:
                        continue
                    # Skip directions that can't be reached
                    if (step_cost := cost(room, p, heading, dir, level)) is None:
                        continue
                    # Accounting for crossing into the room
                    step_cost += 1
                    heapq.heappush(queue, (dist + step_cost, dir.apply(p), dir))

            return None

        START_ROOM = "T"
        LEVELS = 8
        BORDER = max(p.x for p in schematic[START_ROOM].recursive)
        POINT_AT_HEADING = {
            Direction.DOWN: Point(0, BORDER // 2),
            Direction.UP: Point(BORDER, BORDER // 2),
            Direction.LEFT: Point(BORDER // 2, BORDER),
            Direction.RIGHT: Point(BORDER // 2, 0),
        }
        POINT_AT_BORDER = {
            Direction.DOWN: Point(BORDER, BORDER // 2),
            Direction.UP: Point(0, BORDER // 2),
            Direction.LEFT: Point(BORDER // 2, 0),
            Direction.RIGHT: Point(BORDER // 2, BORDER),
        }
        # We're heading right at the start, and heading to the right side of the room
        heading, step = Direction.RIGHT, Direction.RIGHT
        # Account for the initial expansion of `START_ROOM` when counting levels
        res = navigate(START_ROOM, heading, step, LEVELS + 1)
        assert res is not None  # Sanity check
        return res

    schematic = parse(input)
    return deploy(schematic)


def main() -> None:
    input = sys.stdin.read()
    print(solve(input))


if __name__ == "__main__":
    main()
