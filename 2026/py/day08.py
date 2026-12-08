#!/usr/bin/env python3
import time
import typing
from io import StringIO


def sum_at_step(step):
    return step * (step + 1) // 2


def part1(seed, start, length):
    step = 0
    while len(seed) < start + length:
        snippet = seed[step : 2 * step + 1][::-1]
        seed += snippet
        step += 1
    return seed[start : start + length]


def part2(seed, start, length):
    """
    seed[n] ~= seed[ (step-1) + (len(seed)-1) - n ]
      - when n is contained in elements added by step

    step * (step + 1) / 2 + len(original_seed) == len(seed@step)
      - find which step produced the elements containing n
    S * (S + 1) / 2 + Q = n
    S**2 + S - 2(n-Q) = 0
        => a=1, b=1, c=-2(n-Q) (for quadratic equation)
    S = (-1 + sqrt(1 - 4*(-2(n-Q)))) / 2
    S = (-1 + sqrt(1 + (8n - 8Q))) / 2
    """
    start += 100000000000000

    pw = ""
    for n in range(start, start + length):
        # iteratively reduce n until it's in the range [0, len(seed))
        while n >= len(seed):
            # solve for what step to consider
            S = (-1 + (1 + (8 * n - 8 * len(seed))) ** 0.5) / 2
            step = int(S) + 1

            # solve for the length of the seed string at the considered step
            seed_len = step * (step + 1) // 2 + len(seed)

            # solve for the index of the equivalent letter
            n = (step - 1) + (seed_len - 1) - n
        pw += seed[n]
    return pw


def parse_input(data_src: typing.TextIO) -> list[typing.Any]:
    data_src.seek(0)

    seed = data_src.readline().split()[-1]
    start = int(data_src.readline().split()[-1]) - 1
    length = int(data_src.readline().split()[-1])

    return [seed, start, length]


def main():
    (test1_data, test1_answer), (test2_data, test2_answer) = get_test_data()
    with open(__file__[:-3] + "-input.dat") as infile:
        my_part1_answer = part1(*parse_input(test1_data))
        assert my_part1_answer == test1_answer, f"got {my_part1_answer}; should be {test1_answer}"
        solve_part("1", part1, *parse_input(infile), expected="nqjbhnscjqmhnqjb")

        my_part2_answer = part2(*parse_input(test2_data))
        assert my_part2_answer == test2_answer, f"got {my_part2_answer}; should be {test2_answer}"
        solve_part("2", part2, *parse_input(infile), expected="scjjqnhmqsjbhmqs")


def solve_part(part_label: str, part_fn: typing.Callable, *args, expected=None):
    start = time.perf_counter()
    result = part_fn(*args)
    end = time.perf_counter()
    regress = "" if expected is None or result == expected else "** Regression **"
    print(f"Part {part_label}: {result}  ({int((end - start) * 1000)} ms)  {regress}")


def get_test_data() -> tuple[tuple[typing.TextIO, str | float], tuple[typing.TextIO, str | float]]:
    """Keep test data out of the way at the bottom of this file."""
    TEST_INPUT1 = """
Seed: abcde
Password start: 60
Password length: 8
"""
    TEST_ANSWER1 = "dceacbed"

    TEST_INPUT2 = TEST_INPUT1
    TEST_ANSWER2 = "edebcaac"

    return ((StringIO(TEST_INPUT1.strip()), TEST_ANSWER1), (StringIO(TEST_INPUT2.strip()), TEST_ANSWER2))


if __name__ == "__main__":
    main()
