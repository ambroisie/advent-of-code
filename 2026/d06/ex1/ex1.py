#!/usr/bin/env python

import collections
import sys
from collections.abc import Iterator

Light = int
Graph = dict[Light, set[Light]]


def solve(input: str) -> int:
    def parse(input: str) -> Graph:
        res = collections.defaultdict(set)
        for line in input.splitlines():
            p, neighbours = line.split("-")
            for n in neighbours.split(","):
                res[int(p)].add(int(n))
                res[int(n)].add(int(p))
        return res

    def bfs_waves(graph: Graph, start: Light) -> Iterator[set[Light]]:
        frontier = {start}
        seen: set[Light] = set()
        while frontier:
            new_frontier: set[Light] = set()
            for p in frontier:
                seen.add(p)
                for n in graph[p]:
                    if n in seen:
                        continue
                    new_frontier.add(n)
            yield new_frontier
            frontier = new_frontier

    def find_corners(graph: Graph) -> set[Light]:
        return {p for p, n in graph.items() if len(n) == 2}

    def find_middle(graph: Graph) -> Light:
        corners = find_corners(graph)
        for waves in zip(*(bfs_waves(graph, p) for p in corners)):
            if candidate := set.intersection(*waves):
                assert len(candidate) == 1  # Sanity check
                return next(iter(candidate))
        assert False  # Sanity check

    graph = parse(input)
    return find_middle(graph)


def main() -> None:
    input = sys.stdin.read()
    print(solve(input))


if __name__ == "__main__":
    main()
