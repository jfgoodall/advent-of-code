#!/usr/bin/env python3
import itertools
import time
import typing
from io import StringIO

try:
    from tqdm import tqdm
except ImportError:

    def tqdm(iterable=None, **kwargs):
        return iterable


def eval_button(button, start):
    if len(button) == 1:
        return start * 10 + int(button)
    elif button[0] == "*":
        return start * int(button[1])
    elif button[0] == "/":
        return start // int(button[1])
    elif button[0] == "o":
        return int(oct(start)[2:])
    elif button[0] == "b":
        return start // 10
    else:
        return int(str(start).replace(button[0], button[-1]))


def eval_pushes(combo):
    val = 0
    for button in combo:
        val = eval_button(button, start=val)
    return val


def part1(buttons):
    values = set()
    for num_pushes in range(4):
        for combo in itertools.product(*[buttons] * num_pushes):
            values.add(eval_pushes(combo))
    return sum(values)


def part2(buttons):
    values = set()
    new_values = [0]
    while new_values:
        val = new_values.pop()
        values.add(val)
        for button in buttons:
            candidate = eval_button(button, start=val)
            if candidate < 10000 and candidate not in values:
                new_values.append(candidate)
    return sum(values)


def parse_input(data_src: typing.TextIO) -> list[typing.Any]:
    data_src.seek(0)
    buttons = data_src.read().strip().split()
    return [[s[1:-1] for s in buttons]]


def main():
    (test1_data, test1_answer), (test2_data, test2_answer) = get_test_data()
    with open(__file__[:-3] + "-input.dat") as infile:
        my_part1_answer = part1(*parse_input(test1_data))
        assert my_part1_answer == test1_answer, f"got {my_part1_answer}; should be {test1_answer}"
        solve_part("1", part1, *parse_input(infile), expected=25445)

        my_part2_answer = part2(*parse_input(test2_data))
        assert my_part2_answer == test2_answer, f"got {my_part2_answer}; should be {test2_answer}"
        solve_part("2", part2, *parse_input(infile), expected=38265882)


def solve_part(part_label: str, part_fn: typing.Callable, *args, expected=None):
    start = time.perf_counter()
    result = part_fn(*args)
    end = time.perf_counter()
    regress = "" if expected is None or result == expected else "** Regression **"
    print(f"Part {part_label}: {result}  ({int((end - start) * 1000)} ms)  {regress}")


def get_test_data() -> tuple[tuple[typing.TextIO, str | float], tuple[typing.TextIO, str | float]]:
    """Keep test data out of the way at the bottom of this file."""
    TEST_INPUT1 = """
[9] [*9] [/2] [1->9] [oct] [bksp]
"""
    TEST_ANSWER1 = 4268

    TEST_INPUT2 = TEST_INPUT1
    TEST_ANSWER2 = 35332647

    return ((StringIO(TEST_INPUT1.strip()), TEST_ANSWER1), (StringIO(TEST_INPUT2.strip()), TEST_ANSWER2))


if __name__ == "__main__":
    main()
