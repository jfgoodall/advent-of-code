#!/usr/bin/env python3
import itertools
import time
import typing
from collections import Counter
from io import StringIO

try:
    from tqdm import tqdm
except ImportError:

    def tqdm(iterable=None, **kwargs):
        return iterable


def part1(program):
    colors = "roygbv"
    color_map = {color: colors.index(color) for color in colors}
    mapped = [color_map[c] for c in program]

    dist = mapped[0]
    dist += sum((b - a) % len(colors) if a != b else len(colors) for a, b in itertools.pairwise(mapped))
    return dist


def part2(program):
    colors = "roygbv"
    color_map = {color: colors.index(color) for color in colors}

    counts = Counter(program)
    dist = 0
    position = "r"
    for color in "rvbgyo":
        if counts[color] == 0:
            continue
        step = (color_map[color] - color_map[position]) % len(colors) if color != position else 6
        position = color

        dist += step + len(colors) * (counts[color] - 1)
    return dist


def parse_input(data_src: typing.TextIO) -> list[typing.Any]:
    data_src.seek(0)
    return [data_src.read().strip()]


def main():
    (test1_data, test1_answer), (test2_data, test2_answer) = get_test_data()
    with open(__file__[:-3] + "-input.dat") as infile:
        my_part1_answer = part1(*parse_input(test1_data))
        assert my_part1_answer == test1_answer, f"got {my_part1_answer}; should be {test1_answer}"
        solve_part("1", part1, *parse_input(infile), expected=3270)

        my_part2_answer = part2(*parse_input(test2_data))
        assert my_part2_answer == test2_answer, f"got {my_part2_answer}; should be {test2_answer}"
        solve_part("2", part2, *parse_input(infile), expected=5431)


def solve_part(part_label: str, part_fn: typing.Callable, *args, expected=None):
    start = time.perf_counter()
    result = part_fn(*args)
    end = time.perf_counter()
    regress = "" if expected is None or result == expected else "** Regression **"
    print(f"Part {part_label}: {result}  ({int((end - start) * 1000)} ms)  {regress}")


def get_test_data() -> tuple[tuple[typing.TextIO, str | float], tuple[typing.TextIO, str | float]]:
    """Keep test data out of the way at the bottom of this file."""
    TEST_INPUT1 = "obbvb"
    TEST_ANSWER1 = 16

    TEST_INPUT2 = "rybryb"
    TEST_ANSWER2 = 32
    # TEST_INPUT2 = "vrvbvg"
    # TEST_ANSWER2 = 33

    return ((StringIO(TEST_INPUT1.strip()), TEST_ANSWER1), (StringIO(TEST_INPUT2.strip()), TEST_ANSWER2))


if __name__ == "__main__":
    main()
