#!/usr/bin/env python3
import time
import typing
from collections import deque
from dataclasses import dataclass, field
from io import StringIO


@dataclass(slots=True)
class Region:
    robot: tuple[int, int] | None = None
    shelter: tuple[int, int] | None = None
    path: set[tuple[int, int]] = field(default_factory=set)
    terminals: set[tuple[int, int]] = field(default_factory=set)


def print_grid(grid):
    for line in grid:
        print("".join(line))


def iter_grid(grid):
    for i, row in enumerate(grid):
        for j, val in enumerate(row):
            yield i, j, val


def neighbors(grid, i, j):
    deltas = (-1, 0), (1, 0), (0, -1), (0, 1)
    return [(i + di, j + dj) for (di, dj) in deltas if grid[i + di][j + dj] != "#"]


def find_region(grid, i, j):
    region = Region()
    unvisited = [(i, j)]

    while unvisited:
        i, j = unvisited.pop()
        assert (i, j) not in region.path

        region.path.add((i, j))
        adjacent = neighbors(grid, i, j)

        if grid[i][j] == "@":
            assert region.robot is None
            region.robot = i, j
        elif grid[i][j] == "S":
            assert region.shelter is None
            region.shelter = i, j
        elif len(adjacent) == 1:
            region.terminals.add((i, j))

        for adj_i, adj_j in adjacent:
            if (adj_i, adj_j) not in region.path:
                unvisited.append((adj_i, adj_j))

    return region


def collapse_dead_ends(grid, region):
    for i, j in region.terminals:
        while True:
            adjacent = neighbors(grid, i, j)
            if grid[i][j] == "." and len(adjacent) == 1:
                assert grid[i][j] == ".", f"{i=}; {j=}, {grid[i][j]=}"
                region.path.remove((i, j))
                grid[i][j] = "#"
                i, j = adjacent[0]
            else:
                break


def part1(grids):
    result = 1

    for grid in grids:
        region_sum = 0
        for i, j, cell in iter_grid(grid):
            if cell == "@":
                region = find_region(grid, i, j)
                collapse_dead_ends(grid, region)
                region_sum += len(region.path) - 1

        result *= region_sum

    return result


def part2(grids):
    deltas = {
        (-1, 0): "L",
        (1, 0): "R",
        (0, -1): "U",
        (0, 1): "D",
    }
    result = 1
    for grid in grids:
        region_sum = 0

        # BFS too slow on real data :(
        robots = tuple((i, j) for i, j, cell in iter_grid(grid) if cell == "@")
        paths = deque([(0, robots, "")])
        visited = set()
        while True:
            path_len, robots, instructions = paths.popleft()
            if all(grid[i][j] == "S" for i, j in robots):
                region_sum += path_len
                break
            visited.add(robots)
            for di, dj in deltas:  # noqa: PLC0206
                moved = tuple(
                    (
                        i + di,
                        j + dj,
                    )
                    if grid[i + di][j + dj] != "#"
                    else (i, j)
                    for i, j in robots
                )
                if moved not in visited:
                    paths.append((path_len + 1, moved, instructions + deltas[di, dj]))

        result *= region_sum
    return result
    """
    = RRRRDLLLLDDDDRRUURRDD
    1 ....D....DDD.RR..RR..
    2 RRRRD....DDD...uu..dd
    3 rrrr.llllDDDDRRUURRDD
    
    = DDRRRRDDLLDRDRRR
    1 DDRRRRDDll.r.r..
    2 DD....DD...R.RRR
    3 DD....DD...R.RRR
    4 ..RRRRDDLLD.DRR.
    
    = RRRLDLLDDDDRRDDRRRRUULLLUURRRRDDDD
    1 rr.l.l.DDDDRRDDRRRR..lll..rrr.....
    2 rrrl.llDDDD..DDRRRRUULL.UURRRRDDDD
    3 RRrlD..D...RR..RR....lll..rrr.DDDD
    

    'DDDDRRRR + RRRRDDDD
    R'DDDDRRRR + RRRDDDD
    RR'DDDDRRRR + RRDDDD
    RRR'DDDDRRRR + RDDDD
    RRRR'DDDDRRRR + DDDD
    RRRRD'DDDRRRR + DDD
    RRRRDD'DDRRRR + DD
    RRRRDDD'DRRRR + DD
    RRRRDDDD'RRRR + D
    RRRRDDDDR'RRR + 
    RRRRDDDDRR'RR + 
    RRRRDDDDRRR'R + 
    RRRRDDDDRRRR' + 
    'RRRRDDDDRRRR + DDDDRRUURRDD
    D'uRRRRDDDDRRRR + DDDRRUURRDD
    DD'uuRRRRDDDDRRRR + DDRRUURRDD
    DDD'uuuRRRRDDDDRRRR + DRRUURRDD
    DDDD'uuuuRRRRDDDDRRRR + RRUURRDD
    """


def parse_input(data_src: typing.TextIO) -> list[typing.Any]:
    data_src.seek(0)
    grids = data_src.read().split("\n\n")
    parsed_grids = [[list(line) for line in grid.splitlines()] for grid in grids]
    return [parsed_grids]


def main():
    (test1_data, test1_answer), (test2_data, test2_answer) = get_test_data()
    with open(__file__[:-3] + "-input.dat") as infile:
        my_part1_answer = part1(*parse_input(test1_data))
        assert my_part1_answer == test1_answer, f"got {my_part1_answer}; should be {test1_answer}"
        solve_part("1", part1, *parse_input(infile), expected=38725779456)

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
###################
#@#...#@....#@....#
#.#.#.#.###.#.#####
#...#.#.#.#.#.#...#
#.#####.#.#.#.#.#.#
#....S#...#S#...#S#
###################

#########################
#@..#.#@....#@..#.#@....#
#.###.#.#####.#.#.#####.#
#.....#.#...#.#.#.#.#...#
#####.#.#.###.###.#.#.###
#....S#....S#....S#....S#
#########################

#########################
#@..#...#@....#.#@......#
#.#.#.#.#.#####.#.#.#####
#.#...#.#.#.....#.#.....#
#.#######.#.###.#.#####.#
#...#...#.#...#.#.#...#.#
#.#.#.###.###.#.#.###.#.#
#.#....S#.....#S#...#..S#
#########################
"""
    TEST_ANSWER1 = 48384

    TEST_INPUT2 = TEST_INPUT1
    TEST_ANSWER2 = 21 * 16 * 34

    return ((StringIO(TEST_INPUT1.strip()), TEST_ANSWER1), (StringIO(TEST_INPUT2.strip()), TEST_ANSWER2))


if __name__ == "__main__":
    main()
