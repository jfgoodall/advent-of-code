#!/usr/bin/env python3
import time
import typing
from dataclasses import dataclass, field
from io import StringIO

import numpy as np


@dataclass(slots=True)
class Point:
    x: int
    y: int


@dataclass(slots=True)
class Node:
    defn: list[list[str]] = field(default_factory=list)


def add_variable(var_map: dict[str, int], var):
    if var not in var_map:
        var_map[var] = len(var_map) * 2


def get_node_location(nodes: list[tuple[str, list[str]]], target: str) -> Point:
    # count variables and save their column indices
    var_map: dict[str, int] = {}
    for label, defn in nodes:
        add_variable(var_map, label)
        if defn[0] == "between":
            add_variable(var_map, defn[1])
            add_variable(var_map, defn[3])
        elif defn[0][0] in "+-":
            add_variable(var_map, defn[2])

    A = np.zeros((len(nodes) * 2, len(var_map) * 2))
    b = np.zeros((len(nodes) * 2, 1))

    for row_idx, (label, defn) in enumerate(nodes):
        row_idx *= 2
        if defn[0] == "at":
            # A is at c
            # 1A = c
            A[row_idx, var_map[label]] = 1
            A[row_idx + 1, var_map[label] + 1] = 1

            x, y = defn[1].split(",")
            b[row_idx, 0] = int(x)
            b[row_idx + 1, 0] = int(y)
        elif defn[0] == "between":
            # A is between B and C
            # A = (B + C) / 2
            # 1A -0.5B -0.5C = 0
            A[row_idx, var_map[label]] = 1
            A[row_idx + 1, var_map[label] + 1] = 1
            A[row_idx, var_map[defn[1]]] = -0.5
            A[row_idx + 1, var_map[defn[1]] + 1] = -0.5
            A[row_idx, var_map[defn[3]]] = -0.5
            A[row_idx + 1, var_map[defn[3]] + 1] = -0.5
        elif defn[0][0] in "+-":
            # A is c from B
            # A = B + c
            # 1A -1B = c
            A[row_idx, var_map[label]] = 1
            A[row_idx + 1, var_map[label] + 1] = 1
            A[row_idx, var_map[defn[2]]] = -1
            A[row_idx + 1, var_map[defn[2]] + 1] = -1

            x, y = defn[0].split(",")
            b[row_idx, 0] = int(x)
            b[row_idx + 1, 0] = int(y)

    x, _, _, _ = np.linalg.lstsq(A, b, rcond=None)
    x = np.round(x)
    return f"{int(x[var_map[target], 0])},{int(x[var_map[target] + 1, 0])}"


def part1(nodes: list[tuple[str, list[str]]]):
    return get_node_location(nodes, "SHOVEL")


def part2(nodes: list[tuple[str, list[str]]]):
    return get_node_location(nodes, "X")


def parse_input(data_src: typing.TextIO) -> list[typing.Any]:
    data_src.seek(0)
    nodes = []
    for line in data_src.read().splitlines():
        tokens = line.split()
        assert tokens[1] == "is"
        nodes.append((tokens[0], tokens[2:]))
    return [nodes]


def main():
    (test1_data, test1_answer), (_test2_data, _test2_answer) = get_test_data()
    with open("day07-input.dat") as infile:
        my_part1_answer = part1(*parse_input(test1_data))
        assert my_part1_answer == test1_answer, f"got {my_part1_answer}; should be {test1_answer}"
        solve_part("1", part1, *parse_input(infile), expected="10599,11485")

        solve_part("2", part2, *parse_input(infile), expected="14464,16258")


def solve_part(part_label: str, part_fn: typing.Callable, *args, expected=None):
    start = time.perf_counter()
    result = part_fn(*args)
    end = time.perf_counter()
    regress = "" if expected is None or result == expected else "** Regression **"
    print(f"Part {part_label}: {result}  ({int((end - start) * 1000)} ms)  {regress}")


def get_test_data() -> tuple[tuple[typing.TextIO, str | float], tuple[typing.TextIO, str | float]]:
    """Keep test data out of the way at the bottom of this file."""
    TEST_INPUT1 = """
A is at 10606,13707
B is +17,-161 from A
C is -91,+60 from D
E is at 10379,13888
G is +0,-0 from H
SHOVEL is between F and C
F is at 9960,13817
D is between E and B
"""
    TEST_ANSWER1 = "10185,13797"

    TEST_INPUT2 = TEST_INPUT1
    TEST_ANSWER2 = float("nan")

    return ((StringIO(TEST_INPUT1.strip()), TEST_ANSWER1), (StringIO(TEST_INPUT2.strip()), TEST_ANSWER2))


if __name__ == "__main__":
    main()
