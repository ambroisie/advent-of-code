#!/usr/bin/env python

import collections
import sys
from typing import NamedTuple


class Point(NamedTuple):
    x: int
    y: int


Light = int
Graph = dict[Light, set[Light]]
Grid = dict[Light, Point]


def solve(input: str) -> Point:
    def parse(input: str) -> Graph:
        res = collections.defaultdict(set)
        for line in input.splitlines():
            p, neighbours = line.split("-")
            for n in neighbours.split(","):
                res[int(p)].add(int(n))
                res[int(n)].add(int(p))
        return res

    def find_corners(graph: Graph) -> set[Light]:
        return {p for p, n in graph.items() if len(n) == 2}

    def chart_cord(graph: Graph, start: Light, ends: set[Light]) -> list[Light]:
        parents: dict[Light, Light] = {}
        seen = {start}
        frontier = {start}
        while not (found := frontier & ends):
            new_frontier: set[Light] = set()
            for p in frontier:
                seen.add(p)
                for n in graph[p]:
                    if n in seen:
                        continue
                    new_frontier.add(n)
                    parents[n] = p
            frontier = new_frontier

        # Pick one end, arbitrarily
        end = next(iter(found))
        cord = [end]
        while end in parents:
            end = parents[end]
            cord.append(end)
        return cord[::-1]

    def chart_grid(graph: Graph) -> list[list[Light]]:
        res: list[list[Light]] = []
        # Choose an arbitrary corner
        start, *rest = find_corners(graph)
        while graph:
            # Find the string of lights connecting them, add them to the grid
            cord = chart_cord(graph, start, set(rest))
            res.append(cord)
            # Move to the next line down
            # Use `default=start` to avoid throwing on the last cord
            new_start = next((n for n in graph[start] if n not in cord), start)
            new_dest = [n for n in graph[cord[-1]] if n not in cord]
            start, rest = new_start, new_dest
            # And remove this line from the graph
            for n in cord:
                for p in graph.pop(n):
                    graph[p].remove(n)
        return res

    def to_grid(graph: Graph, landmarks: dict[Light, Point]) -> Grid:
        def flip(raw_grid: list[list[Light]]) -> list[list[Light]]:
            return raw_grid[::-1]

        def rotate(raw_grid: list[list[Light]]) -> list[list[Light]]:
            assert len(raw_grid) == len(raw_grid[0])  # Sanity check
            n = len(raw_grid)
            return [[raw_grid[n - y - 1][x] for y in range(n)] for x in range(n)]

        def grid_delta(grid: Grid, landmarks: dict[Light, Point]) -> Point | None:
            def delta(point: Point, other: Point) -> Point:
                return Point(*(o - p for p, o in zip(point, other)))

            first = next(iter(landmarks))
            deltas = {l: delta(landmarks[first], p) for l, p in landmarks.items()}
            actual_deltas = {l: delta(grid[first], grid[l]) for l in landmarks}
            if deltas != actual_deltas:
                return None
            return delta(grid[first], landmarks[first])

        def apply_delta(grid: Grid, delta: Point) -> Grid:
            dx, dy = delta
            return {l: Point(p.x + dx, p.y + dy) for l, p in grid.items()}

        raw_grid = chart_grid(graph)
        # For each flip
        for _ in range(2):
            raw_grid = flip(raw_grid)
            # For each rotation
            for _ in range(4):
                raw_grid = rotate(raw_grid)
                # Construct the grid
                grid: Grid = {}
                for x, line in enumerate(raw_grid):
                    for y, light in enumerate(line):
                        grid[light] = Point(x, y)
                # Check if we found the correct orientation
                if (delta := grid_delta(grid, landmarks)) is None:
                    continue
                # Apply the delta and return the grid
                return apply_delta(grid, delta)
        assert False  # Sanity check

    graph = parse(input)
    LANDMARKS = {
        1: Point(47, 30),
        2: Point(29, 59),
        3: Point(56, 35),
    }
    grid = to_grid(graph, LANDMARKS)
    return grid[2026]


def main() -> None:
    input = sys.stdin.read()
    print(solve(input))


if __name__ == "__main__":
    main()
