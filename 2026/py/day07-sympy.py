#!/usr/bin/env python3
import time
import typing
from collections import defaultdict
from dataclasses import dataclass, field
from io import StringIO

from sympy import Matrix, solve, symbols
from sympy.parsing.sympy_parser import parse_expr


@dataclass(slots=True)
class Point:
    x: int
    y: int


@dataclass(slots=True)
class Node:
    defn: list[list[str]] = field(default_factory=list)
    coord: Point | None = None


def get_node_location(nodes: dict[str, Node], target: str) -> Point:
    local_vars = {}
    equations = []

    for label, node in nodes.items():
        for defn in node.defn:
            vars_used = [label]
            if defn[0] == "at":
                loc = defn[1].split(",")
                eq_str = f"{label} = Matrix([{int(loc[0])}, {int(loc[1])}])"
            elif defn[0] == "between":
                eq_str = f"{label} = ({defn[1]} + {defn[3]}) / 2"
                vars_used += [defn[1], defn[3]]
            elif defn[0] == "aligned":
                eq_str = f"{label} = {defn[2]} + ({defn[2]} - {defn[1]})"
                vars_used += [defn[1], defn[2]]
            elif defn[0][0] in "+-":
                delta = defn[0].split(",")
                eq_str = f"{label} = {defn[2]} + Matrix([{int(delta[0])}, {int(delta[1])}])"
                vars_used += [defn[2]]

            for v in vars_used:
                if v not in local_vars:
                    x, y = symbols(f"{v}_x {v}_y")
                    local_vars[v] = Matrix([x, y])

            lhs_str, rhs_str = eq_str.split("=")
            lhs = parse_expr(lhs_str, local_dict=local_vars)
            rhs = parse_expr(rhs_str, local_dict=local_vars)
            equations.extend(list(rhs - lhs))

    solution = solve(equations, dict=True)[0]
    return f"{solution[symbols(target + '_x')]},{solution[symbols(target + '_y')]}"


def part1(nodes: dict[str, Node]):
    return get_node_location(nodes, "SHOVEL")


def part2(nodes: dict[str, Node]):
    return get_node_location(nodes, "X")


def parse_input(data_src: typing.TextIO) -> list[typing.Any]:
    data_src.seek(0)
    nodes = defaultdict(Node)
    for line in data_src.read().splitlines():
        tokens = line.split()
        assert tokens[1] == "is"
        nodes[tokens[0]].defn.append(tokens[2:])
    return [nodes]


def main():
    (test1_data, test1_answer), (_test2_data, _test2_answer) = get_test_data()
    with open(__file__[:-3] + "-input.dat") as infile:
        my_part1_answer = part1(*parse_input(test1_data))
        assert my_part1_answer == test1_answer, f"got {my_part1_answer}; should be {test1_answer}"
        solve_part("1", part1, *parse_input(infile), expected="10599,11485")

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
