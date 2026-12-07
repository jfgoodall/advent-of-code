#!/usr/bin/env python3
import time
import typing
from collections import defaultdict
from io import StringIO

import numpy as np

try:
    from tqdm import tqdm
except ImportError:

    def tqdm(iterable=None, **kwargs):
        return iterable


def build_net(connections):
    # construct the fully connected network
    net = defaultdict(set)
    for node, neighbors in connections:
        for neighbor in neighbors:
            net[node].add(neighbor)
            net[neighbor].add(node)
    return net


def build_grid(net):
    square_size = int(len(net) ** 0.5)
    grid = np.zeros((square_size, square_size), dtype=int)

    # find any corner
    node = 0
    for node in net:
        if len(net[node]) == 2:
            grid[0, 0] = node
            break

    # fill in the first row of the grid using # of connections as condition
    for col in range(1, square_size):
        for neighbor in net[node]:
            if len(net[neighbor]) < 4:
                grid[0, col] = neighbor
                net[node].remove(neighbor)
                net[neighbor].remove(node)
                node = neighbor
                break

    # fill in the rest of the rows
    for row in range(1, square_size):
        # find the value for the first column in the next row
        neighbor = grid[row - 1, 0]
        assert len(net[neighbor]) == 1
        node = next(iter(net[neighbor]))
        grid[row, 0] = node
        net[node].remove(neighbor)
        net[neighbor].remove(node)

        # fill in the first row of the grid using connection to row above as condition
        for col in range(1, square_size):
            for neighbor in net[node]:
                if grid[row - 1, col] in net[neighbor]:
                    grid[row, col] = neighbor
                    net[node].remove(neighbor)
                    net[neighbor].remove(node)
                    node = neighbor
                    break

    return grid


def part1(connections):
    net = build_net(connections)

    # discard every node that's an edge until the center point is all that's left
    while len(net) > 1:
        pruned_nodes = [node for node in net if len(net[node]) < 4]
        for node in pruned_nodes:
            for neighbor in net[node]:
                net[neighbor].remove(node)
            del net[node]
    return next(iter(net))


def part2(connections, test=False):
    net = build_net(connections)
    grid = build_grid(net)

    if test:  # test data in description this time, not represented in the input data
        pt1 = np.array((11, 20))  # test values
        pt2 = np.array((10, 22))
        pt3 = np.array((12, 20))
        target_val = 7
    else:
        pt1 = np.array((47, 30))
        pt2 = np.array((29, 59))
        pt3 = np.array((56, 35))
        target_val = 2026

    # iterate through all the transformation combos of flips and rotates
    for horz in (False, True):
        for vert in (False, True):
            for rot in range(4):
                xform = grid.copy()
                if horz:
                    xform = np.flipud(xform)
                if vert:
                    xform = np.fliplr(xform)
                xform = np.rot90(xform, k=rot)

                offset = pt1 - np.argwhere(xform == 1)[0]
                if np.array_equal(np.argwhere(xform == 2)[0] + offset, pt2) and np.array_equal(
                    np.argwhere(xform == 3)[0] + offset, pt3
                ):
                    coords = np.argwhere(xform == target_val)[0] + offset
                    return f"{coords[0]},{coords[1]}"


def parse_input(data_src: typing.TextIO) -> list[typing.Any]:
    data_src.seek(0)
    lines = data_src.read().splitlines()
    data = []
    for line in lines:
        node, neighbors = line.split("-")
        data.append((int(node), tuple(map(int, neighbors.split(",")))))
    return [data]


def main():
    (test1_data, test1_answer), (test2_data, test2_answer) = get_test_data()
    with open(__file__[:-3] + "-input.dat") as infile:
        my_part1_answer = part1(*parse_input(test1_data))
        assert my_part1_answer == test1_answer, f"got {my_part1_answer}; should be {test1_answer}"
        solve_part("1", part1, *parse_input(infile), expected=1461)

        my_part2_answer = part2(*parse_input(test2_data), test=True)
        assert my_part2_answer == test2_answer, f"got {my_part2_answer}; should be {test2_answer}"
        solve_part("2", part2, *parse_input(infile), expected="34,39")


def solve_part(part_label: str, part_fn: typing.Callable, *args, expected=None):
    start = time.perf_counter()
    result = part_fn(*args)
    end = time.perf_counter()
    regress = "" if expected is None or result == expected else "** Regression **"
    print(f"Part {part_label}: {result}  ({int((end - start) * 1000)} ms)  {regress}")


def get_test_data() -> tuple[tuple[typing.TextIO, str | float], tuple[typing.TextIO, str | float]]:
    """Keep test data out of the way at the bottom of this file."""
    TEST_INPUT1 = """
7-8
6-9,8
1-4,6
5-7,6,2
9-2,4
3-1
8-3
"""
    TEST_ANSWER1 = 6

    TEST_INPUT2 = TEST_INPUT1
    TEST_ANSWER2 = "12,22"

    return ((StringIO(TEST_INPUT1.strip()), TEST_ANSWER1), (StringIO(TEST_INPUT2.strip()), TEST_ANSWER2))


if __name__ == "__main__":
    main()
