#!/usr/bin/env python3
import time
import typing
from io import StringIO

try:
    from tqdm import tqdm
except ImportError:

    def tqdm(iterable=None, **kwargs):
        return iterable


def calc_num_instructions(code):
    for length in range(1, len(code)):
        bins = ["?"] * length
        for idx, instr in enumerate(code):
            if instr == "?":
                continue
            idx %= length
            if bins[idx] == "?":
                bins[idx] = instr
            elif bins[idx] != instr:
                break
        else:
            return length
    return len(code)


def part1(codes):
    return sum(calc_num_instructions(code) for code in codes)


def part2(codes):
    code = "".join(codes)
    return calc_num_instructions(code)


def parse_input(data_src: typing.TextIO) -> list[typing.Any]:
    data_src.seek(0)
    return [data_src.read().splitlines()]


def main():
    (test1_data, test1_answer), (test2_data, test2_answer) = get_test_data()
    with open(__file__[:-3] + "-input.dat") as infile:
        my_part1_answer = part1(*parse_input(test1_data))
        assert my_part1_answer == test1_answer, f"got {my_part1_answer}; should be {test1_answer}"
        solve_part("1", part1, *parse_input(infile), expected=7931)

        my_part2_answer = part2(*parse_input(test2_data))
        assert my_part2_answer == test2_answer, f"got {my_part2_answer}; should be {test2_answer}"
        solve_part("2", part2, *parse_input(infile), expected=1591)


def solve_part(part_label: str, part_fn: typing.Callable, *args, expected=None):
    start = time.perf_counter()
    result = part_fn(*args)
    end = time.perf_counter()
    regress = "" if expected is None or result == expected else "** Regression **"
    print(f"Part {part_label}: {result}  ({int((end - start) * 1000)} ms)  {regress}")


def get_test_data() -> tuple[tuple[typing.TextIO, str | float], tuple[typing.TextIO, str | float]]:
    """Keep test data out of the way at the bottom of this file."""
    TEST_INPUT1 = """
rgbrgbrgbr
?rv
o??v???y
??bg?v??
??b?????
???
"""
    TEST_ANSWER1 = 16

    TEST_INPUT2 = """
rro??
?g
?g???
??r?????
??g?
??
yy?v?o
???v
b?g??
?y??v?or
????r?o
??
?????
?r??v?r
"""
    TEST_ANSWER2 = 16

    return ((StringIO(TEST_INPUT1.strip()), TEST_ANSWER1), (StringIO(TEST_INPUT2.strip()), TEST_ANSWER2))


if __name__ == "__main__":
    main()
