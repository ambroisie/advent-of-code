#!/usr/bin/env python

import collections
import copy
import enum
import itertools
import sys
from collections.abc import Callable, Hashable, Iterable
from typing import NamedTuple, Self


class Point(NamedTuple):
    x: int
    y: int


class Tile(enum.StrEnum):
    OBSTRUCTION = "#"
    DAMAGED = "."
    VERTICAL = "|"
    HORIZONTAL = "-"
    DR_CORNER = "F"
    DL_CORNER = "7"
    UR_CORNER = "L"
    UL_CORNER = "J"

    @property
    def is_pipe(self) -> bool:
        match self:
            case Tile.OBSTRUCTION | Tile.DAMAGED:
                return False
            case _:
                return True

    @property
    def directions(self) -> set["Direction"]:
        match self:
            case Tile.OBSTRUCTION:
                return set()
            case Tile.DAMAGED:
                return set(Direction)
            case Tile.VERTICAL:
                return {Direction.UP, Direction.DOWN}
            case Tile.HORIZONTAL:
                return {Direction.LEFT, Direction.RIGHT}
            case Tile.DR_CORNER:
                return {Direction.DOWN, Direction.RIGHT}
            case Tile.DL_CORNER:
                return {Direction.DOWN, Direction.LEFT}
            case Tile.UR_CORNER:
                return {Direction.UP, Direction.RIGHT}
            case Tile.UL_CORNER:
                return {Direction.UP, Direction.LEFT}

    @classmethod
    def from_forced_edges(cls, edges: set["Direction"]) -> Self:
        assert len(edges) == 2  # Sanity check

        if edges == {Direction.UP, Direction.DOWN}:
            return cls.VERTICAL
        if edges == {Direction.LEFT, Direction.RIGHT}:
            return cls.HORIZONTAL
        if edges == {Direction.DOWN, Direction.RIGHT}:
            return cls.DR_CORNER
        if edges == {Direction.DOWN, Direction.LEFT}:
            return cls.DL_CORNER
        if edges == {Direction.UP, Direction.RIGHT}:
            return cls.UR_CORNER
        if edges == {Direction.UP, Direction.LEFT}:
            return cls.UL_CORNER

        assert False  # Sanity check


class Direction(enum.Enum):
    UP = Point(-1, 0)
    DOWN = Point(1, 0)
    LEFT = Point(0, -1)
    RIGHT = Point(0, 1)

    def reverse(self) -> Self:
        dx, dy = self.value
        return Direction(Point(-dx, -dy))

    def apply(self, p: Point) -> Point:
        dx, dy = self.value
        return Point(p.x + dx, p.y + dy)

    def connects_to(self, tile: Tile) -> bool:
        return (
            tile
            in {
                Direction.UP: {
                    Tile.DAMAGED,
                    Tile.VERTICAL,
                    Tile.DR_CORNER,
                    Tile.DL_CORNER,
                },
                Direction.DOWN: {
                    Tile.DAMAGED,
                    Tile.VERTICAL,
                    Tile.UR_CORNER,
                    Tile.UL_CORNER,
                },
                Direction.RIGHT: {
                    Tile.DAMAGED,
                    Tile.HORIZONTAL,
                    Tile.UL_CORNER,
                    Tile.DL_CORNER,
                },
                Direction.LEFT: {
                    Tile.DAMAGED,
                    Tile.HORIZONTAL,
                    Tile.UR_CORNER,
                    Tile.DR_CORNER,
                },
            }[self]
        )


class UnionFind:
    _parent: list[int]
    _rank: list[int]
    _num_sets: int

    def __init__(self, size: int) -> None:
        # Each node is in its own set, making it its own parent...
        self._parent = list(range(size))
        # ... And its rank 0
        self._rank = [0] * size
        self._num_sets = size

    @property
    def num_sets(self) -> int:
        return self._num_sets

    def find(self, elem: int) -> int:
        while (parent := self._parent[elem]) != elem:
            # Replace each parent link by a link to the grand-parent
            elem, self._parent[elem] = parent, self._parent[parent]
        return elem

    def union(self, lhs: int, rhs: int) -> bool:
        lhs = self.find(lhs)
        rhs = self.find(rhs)
        # Bail out early if they already belong to the same set
        if lhs == rhs:
            return False
        # Always keep `lhs` as the taller tree
        if self._rank[lhs] < self._rank[rhs]:
            lhs, rhs = rhs, lhs
        # Merge the smaller tree into the taller one
        self._parent[rhs] = lhs
        # Update the rank when merging trees of approximately the same size
        if self._rank[lhs] == self._rank[rhs]:
            self._rank[lhs] += 1
        self._num_sets -= 1
        return True

    def sets(self) -> dict[int, set[int]]:
        res: dict[int, set[int]] = collections.defaultdict(set)
        for elem in range(len(self._parent)):
            res[self.find(elem)].add(elem)
        return dict(res)


class DisjointSet[T: Hashable]:
    _values: list[T]
    _to_index: dict[T, int]
    _sets: UnionFind

    def __init__(self, values: Iterable[T]) -> None:
        self._values = list(values)
        self._to_index = {v: i for i, v in enumerate(self._values)}
        self._sets = UnionFind(len(self._values))

    @property
    def num_sets(self) -> int:
        return self._sets.num_sets

    def find(self, elem: T) -> T:
        return self._values[self._sets.find(self._to_index[elem])]

    def union(self, lhs: T, rhs: T) -> bool:
        return self._sets.union(self._to_index[lhs], self._to_index[rhs])

    def sets(self) -> dict[T, set[T]]:
        sets = self._sets.sets()
        return {
            self._values[r]: {self._values[i] for i in values}
            for r, values in sets.items()
        }


type Board = dict[Point, Tile]


def solve(input: str) -> int:
    def parse(input: str) -> Board:
        return {
            Point(x, y): Tile(c)
            for x, line in enumerate(input.splitlines())
            for y, c in enumerate(line)
        }

    def is_board_valid(board: Board, damaged_allowed: bool = True) -> bool:
        for p, tile in board.items():
            open, closed = tile.directions, (set(Direction) - tile.directions)
            if tile == Tile.DAMAGED:
                if damaged_allowed:
                    continue
                return False
            for dir in open:
                if dir.apply(p) not in board:
                    return False
                neighbour = board[dir.apply(p)]
                if not dir.connects_to(neighbour):
                    return False
                if not dir.reverse() in neighbour.directions:
                    return False
            for dir in closed:
                if dir.apply(p) not in board:
                    continue
                neighbour = board[dir.apply(p)]
                if neighbour == Tile.DAMAGED:
                    continue
                if dir.connects_to(neighbour):
                    return False
                if dir.reverse() in neighbour.directions:
                    return False
        return True

    def deduce(board: Board) -> Board:
        open_edges: dict[Point, set[Direction]] = {
            p: {dir for dir in tile.directions if dir.apply(p) in board}
            for p, tile in board.items()
        }
        board = copy.copy(board)
        # Remove edges if they are not reflexive
        for p, edges in open_edges.items():
            for dir in Direction:
                if dir in edges:
                    continue
                n = dir.apply(p)
                if n not in board:
                    continue
                open_edges[n].discard(dir.reverse())
        # Keep track of every (disjoint) pipe chain
        pipes = DisjointSet(p for p, tile in board.items() if tile != Tile.OBSTRUCTION)
        for p, tile in board.items():
            if not tile.is_pipe:
                continue
            # We extend the pipe to the neighbouring tile, including damaged ones
            for dir in tile.directions:
                pipes.union(p, dir.apply(p))
        # Remove any edge that connects a pipe chain to itself
        # unless it is the only component remaining
        if pipes.num_sets > 1:
            for p, edges in open_edges.items():
                if board[p] != Tile.DAMAGED:
                    continue
                for dir in copy.copy(edges):
                    n = dir.apply(p)
                    if board[n] != Tile.DAMAGED:
                        continue
                    # This would connect a pipe to itself, remove it
                    if pipes.find(p) == pipes.find(n):
                        edges.discard(dir)
                        open_edges[n].discard(dir.reverse())
        # Any tile with fewer than two edges must be an obstruction
        for p, edges in open_edges.items():
            if len(edges) < 2:
                board[p] = Tile.OBSTRUCTION
        # Now we naively force tiles from the set of open edges
        for p, edges in open_edges.items():
            # We can only force a tile if it has 2 edges
            if len(edges) != 2:
                continue
            board[p] = Tile.from_forced_edges(edges)
        # Then force tiles that have exactly two pipes moving into them
        for p, tile in board.items():
            edges = {
                dir
                for dir in tile.directions
                if (t := board.get(dir.apply(p), Tile.OBSTRUCTION)) != Tile.DAMAGED
                and dir.reverse() in t.directions
            }
            if len(edges) != 2:
                continue
            board[p] = Tile.from_forced_edges(edges)
        assert is_board_valid(board)  # Sanity check
        return board

    def fixpoint[T](f: Callable[[T], T], v: T) -> T:
        while (new := f(v)) != v:
            v = new
        return v

    def print_time(board: Board) -> int:
        COST = {
            Tile.OBSTRUCTION: 0,
            Tile.DAMAGED: 0,
            Tile.VERTICAL: 2,
            Tile.HORIZONTAL: 3,
            Tile.DR_CORNER: 5,
            Tile.DL_CORNER: 7,
            Tile.UR_CORNER: 11,
            Tile.UL_CORNER: 13,
        }
        max_x, max_y = max(p.x for p in board), max(p.y for p in board)
        res = 0
        for x, y in itertools.product(range(max_x + 1), range(max_y + 1)):
            cost = COST[board[Point(x, y)]]
            factor = 1 + x + 1000 * y
            res += cost * factor
        return res

    board = parse(input)
    board = fixpoint(deduce, board)
    assert is_board_valid(board, damaged_allowed=False)  # Sanity check
    return print_time(board)


def main() -> None:
    input = sys.stdin.read()
    print(solve(input))


if __name__ == "__main__":
    main()
