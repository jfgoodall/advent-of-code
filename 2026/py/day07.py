#!/usr/bin/env python3
import time
import typing
from io import StringIO
from typing import NamedTuple


class Point(NamedTuple):
    x: int
    y: int


class Node(NamedTuple):
    instr: list[str]
    coord: Point | None = None


def add_implicit_nodes(nodes):
    implicit_nodes = []
    for label, node in nodes.items():
        if node.instr[0] == "between":
            if node.instr[1] not in nodes:
                implicit_nodes.append((node.instr[1], Node(instr=["aligned", node.instr[3], label])))
            if node.instr[3] not in nodes:
                implicit_nodes.append((node.instr[3], Node(instr=["aligned", node.instr[1], label])))
        if node.instr[0][0] in "+-" and node.instr[2] not in nodes:
            delta = node.instr[0].split(",")
            dx = int(delta[0]) * -1
            dy = int(delta[1]) * -1
            implicit_nodes.append((node.instr[2], Node(instr=[f"{dx:+},{dy:+}", "from", label])))

    for label, node in implicit_nodes:
        nodes[label] = node


def get_node_location(nodes: dict[str, Node], target: str) -> Point:
    node = nodes[target]
    if node.coord:
        return node.coord

    pt = None
    if node.instr[0] == "at":
        loc = node.instr[1].split(",")
        pt = Point(int(loc[0]), int(loc[1]))
    elif node.instr[0] == "between":
        a = get_node_location(nodes, node.instr[1])
        b = get_node_location(nodes, node.instr[3])
        pt = Point(
            (a.x + b.x) // 2,
            (a.y + b.y) // 2,
        )
    elif node.instr[0] == "aligned":
        a = get_node_location(nodes, node.instr[1])
        b = get_node_location(nodes, node.instr[2])
        pt = Point(
            b.x + (b.x - a.x),
            b.y + (b.y - a.y),
        )
    elif node.instr[0][0] in "+-":
        a = get_node_location(nodes, node.instr[2])
        delta = node.instr[0].split(",")
        pt = Point(
            a.x + int(delta[0]),
            a.y + int(delta[1]),
        )

    assert pt
    nodes[target] = node._replace(coord=pt)
    return pt


def part1(nodes: dict[str, Node]):
    add_implicit_nodes(nodes)
    pt = get_node_location(nodes, "SHOVEL")
    return f"{pt.x},{pt.y}"


def part2(nodes: dict[str, Node]):
    add_implicit_nodes(nodes)
    pt = get_node_location(nodes, "X")
    return f"{pt.x},{pt.y}"


def parse_input(data_src: typing.TextIO) -> list[typing.Any]:
    data_src.seek(0)
    nodes = {}
    for line in data_src.read().splitlines():
        tokens = line.split()
        assert tokens[1] == "is"
        nodes[tokens[0]] = Node(instr=tokens[2:])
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
