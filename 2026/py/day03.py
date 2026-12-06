#!/usr/bin/env python3
import itertools
import time
import typing
from io import StringIO

import numpy as np

try:
    from tqdm import tqdm
except ImportError:

    def tqdm(iterable=None, **kwargs):
        return iterable


def part1(grid):
    rows = {}
    for i in range(grid.shape[0]):
        cols = np.nonzero(grid[i])[0]
        if cols.size:
            rows[i] = set(itertools.combinations(cols, 2))

    count = 0
    for i, row in rows.items():
        for top_pair in row:
            size = top_pair[1] - top_pair[0]
            count += top_pair in rows.get(i + size, set())
    return count


def part2(grid):
    points = {index for index, val in np.ndenumerate(grid) if val}
    squares = set()
    for a, b in itertools.combinations(points, 2):
        drow = b[0] - a[0]
        dcol = b[1] - a[1]
        c = b[0] + dcol, b[1] - drow
        d = c[0] - drow, c[1] - dcol
        if c in points and d in points:
            squares.add(tuple(sorted((a, b, c, d))))
    return len(squares)


def parse_input(data_src: typing.TextIO) -> list[typing.Any]:
    data_src.seek(0)

    lines = data_src.read().splitlines()
    grid = np.ndarray((len(lines), len(lines[0])), dtype=bool)

    for row, line in enumerate(lines):
        for col, ch in enumerate(line):
            grid[row, col] = ch == "#"

    return [grid]  # note: return single item as [item] for *parse_input


def main():
    (test1_data, test1_answer), (test2_data, test2_answer) = get_test_data()
    with open(__file__[:-3] + "-input.dat") as infile:
        my_part1_answer = part1(*parse_input(test1_data))
        assert my_part1_answer == test1_answer, f"got {my_part1_answer}; should be {test1_answer}"
        solve_part("1", part1, *parse_input(infile), expected=None)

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
#####
#####
#####
#####
#####
"""
    TEST_ANSWER1 = 30

    TEST_INPUT2 = """
..#....
....#..
.#....#
...#...
#....#.
..#....
....#..
"""
    TEST_ANSWER2 = 6

    return ((StringIO(TEST_INPUT1.strip()), TEST_ANSWER1), (StringIO(TEST_INPUT2.strip()), TEST_ANSWER2))


if __name__ == "__main__":
    main()
