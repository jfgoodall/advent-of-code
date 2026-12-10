#!/usr/bin/env python3
import time
import typing
from collections import namedtuple
from dataclasses import dataclass
from enum import Enum, auto
from io import StringIO


class Path(Enum):
    connected = auto()
    blocked = auto()
    empty = auto()


Point = namedtuple("Point", ["i", "j"])


@dataclass(slots=True)
class Neighbors:
    up: Path = Path.blocked
    down: Path = Path.blocked
    left: Path = Path.blocked
    right: Path = Path.blocked

    @classmethod
    def create(cls, grid, i, j):
        n = Neighbors()
        rows = len(grid)
        cols = len(grid[0])
        for field_name, drow, dcol, connectors in (
            ("up", -1, 0, "|F7"),
            ("down", 1, 0, "|LJ"),
            ("left", 0, -1, "-FL"),
            ("right", 0, 1, "-7J"),
        ):
            n_i = i + drow
            n_j = j + dcol

            if n_i >= 0 and n_i < rows and n_j >= 0 and n_j < cols:
                n_val = grid[n_i][n_j]
                if n_val == ".":
                    setattr(n, field_name, Path.empty)
                elif n_val in connectors:
                    setattr(n, field_name, Path.connected)
        return n


def iter_grid(grid):
    for i, row in enumerate(grid):
        for j, val in enumerate(row):
            yield i, j, val


def print_grid(grid):
    for line in grid:
        print("".join(line))


def resolve_trace(grid, i, j):
    n = Neighbors.create(grid, i, j)
    if n.up is Path.connected and n.left is Path.connected:
        grid[i][j] = "J"
    elif n.up is Path.connected and n.right is Path.connected:
        grid[i][j] = "L"
    elif n.up is Path.connected and n.down is Path.connected:
        grid[i][j] = "|"
    elif n.down is Path.connected and n.left is Path.connected:
        grid[i][j] = "7"
    elif n.down is Path.connected and n.right is Path.connected:
        grid[i][j] = "F"
    elif n.left is Path.connected and n.right is Path.connected:
        grid[i][j] = "-"
    elif n.up is Path.blocked and n.left is Path.blocked:
        grid[i][j] = "F"
    elif n.up is Path.blocked and n.right is Path.blocked:
        grid[i][j] = "7"
    elif n.up is Path.blocked and n.down is Path.blocked:
        grid[i][j] = "-"
    elif n.down is Path.blocked and n.left is Path.blocked:
        grid[i][j] = "L"
    elif n.down is Path.blocked and n.right is Path.blocked:
        grid[i][j] = "J"
    elif n.left is Path.blocked and n.right is Path.blocked:
        grid[i][j] = "|"
    else:
        return False
    return True


def calc_cost(grid):
    cost_map = {
        "|": 2,
        "-": 3,
        "F": 5,
        "7": 7,
        "L": 11,
        "J": 13,
    }
    return sum(cost_map.get(val, 0) * (1 + i + j * 1000) for i, j, val in iter_grid(grid))


def part1(grid):
    damaged = {Point(i, j) for i, j, val in iter_grid(grid) if val == "."}
    num_damaged = -1
    while len(damaged) != num_damaged:
        num_damaged = len(damaged)
        repaired = set()
        for i, j in damaged:
            if resolve_trace(grid, i, j):
                repaired.add(Point(i, j))
        damaged -= repaired

    return calc_cost(grid)


def walk_path(grid, start):
    # path_map = {
    #     ("|", "|"): None,
    #     ("|", "7"): None,
    #     ("|", "F"): None,
    #     ("|", "J"): None,
    #     ("|", "L"): None,
    # }

    def walk_away_from(pt, origin):
        while grid[pt.i][pt.j] == ".":
            pass
        return pt


def part2(grid):
    """
    track endpoints of connected segments; iterate on those instead
    extend each endpoint as far as it's forced to go then check for cycle
    """
    damaged = set()
    for i, j, val in iter_grid(grid):
        if val == ".":
            damaged.add(Point(i, j))
        elif val != "#":
            # p1, p2 = walk_path(Point(i, j))
            pass


def parse_input(data_src: typing.TextIO) -> list[typing.Any]:
    data_src.seek(0)
    grid = [list(line) for line in data_src.read().splitlines()]
    return [grid]


def main():
    (test1_data, test1_answer), (test2_data, test2_answer) = get_test_data()
    with open(__file__[:-3] + "-input.dat") as infile:
        my_part1_answer = part1(*parse_input(test1_data))
        assert my_part1_answer == test1_answer, f"got {my_part1_answer}; should be {test1_answer}"
        solve_part("1", part1, *parse_input(infile), expected=8037864807)

        my_part2_answer = part2(*parse_input(test2_data))
        assert my_part2_answer == test2_answer, f"got {my_part2_answer}; should be {test2_answer}"
        solve_part("2", part2, *parse_input(infile), expected=None)


def solve_part(part_label: str, part_fn: typing.Callable, *args, expected=None):
    start = time.perf_counter()
    result = part_fn(*args)
    end = time.perf_counter()
    regress = "" if expected is None or result == expected else "** Regression **"
    print(f"Part {part_label}: {result}  ({int((end - start) * 1000)} ms)  {regress}")


def get_test_data() -> tuple[tuple[typing.TextIO, str | float], tuple[typing.TextIO, str | float]]:
    """Keep test data out of the way at the bottom of this file."""
    TEST_INPUT1 = """
..........
.|.F..|...
..|....-..
...L.F-..J
L...#...-.
.....-...|
..7#L..|..
|.........
..||..-.-.
..........
"""
    TEST_ANSWER1 = 1853455

    TEST_INPUT2 = TEST_INPUT1
    TEST_ANSWER2 = 2663193

    return ((StringIO(TEST_INPUT1.strip()), TEST_ANSWER1), (StringIO(TEST_INPUT2.strip()), TEST_ANSWER2))


if __name__ == "__main__":
    main()
