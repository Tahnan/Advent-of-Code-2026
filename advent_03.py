import itertools
from pathlib import Path

import aoc_util
from grid_util import Grid, turn_cw

TEST_CASE = """
#.#.#
.....
#.#.#
.....
#.#.#
""".strip()

SECOND_TEST = """
#.###
.##.#
##.##
.#.#.
.##.#
""".strip()

THIRD_TEST = """
#######
#######
#######
#######
#######
#######
#######
""".strip()


def parse_data(data):
    # pre-defined in case it's needed
    return Grid.from_text(data.strip())


def get_corners(x, y, size):
    return ((x + size, y), (x, y + size), (x + size, y + size))


def get_skew_corners(x1, y1, x2, y2):
    dx = x2 - x1
    dy = y2 - y1
    return {(x1 + dy, y1 - dx), (x2 + dy, y2 - dx)}


def part_one(data=TEST_CASE, debug=False):
    grid = parse_data(data)
    square_count = 0
    for (x, y), content in grid.items():
        if content != '#':
            continue
        size = 1
        while True:
            other_coords = get_corners(x, y, size)
            if any(c not in grid for c in other_coords):
                break
            if all(grid[c] == '#' for c in other_coords):
                square_count += 1
            size += 1
    return square_count


def part_two(data=TEST_CASE, debug=False):
    grid = parse_data(data)
    hashes = {coord for coord, content in grid.items() if content == '#'}
    found = set()
    for c1, c2 in itertools.combinations(hashes, 2):
        other_coords = get_skew_corners(*c1, *c2)
        if other_coords.issubset(hashes):
            if debug:
                print(c1, c2, *other_coords)
            found.add(tuple(sorted((c1, c2, *other_coords))))
    return len(found)


def part_two_revised(data=TEST_CASE, debug=False):
    grid = parse_data(data)
    hashes = {coord for coord, content in grid.items() if content == '#'}
    count = 0
    for c1 in sorted(hashes):
        hashes.discard(c1)
        for c2 in hashes:
            other_coords = get_skew_corners(*c1, *c2)
            if other_coords.issubset(hashes):
                count += 1
    return count


if __name__ == '__main__':
    import time
    day = Path(__file__).name[7:9]
    input_file = aoc_util.get_input_file(day)
    with input_file.open() as f:
        DATA = f.read()

    print('Starting:', time.ctime())
    for fn, kwargs in (
        (part_one, {}),
        (part_one, {'data': DATA}),
        (part_two, {}),
        (part_two, {'data': SECOND_TEST}),
        (part_two, {'data': THIRD_TEST}),
        (part_two, {'data': DATA}),
        (part_two_revised, {'data': DATA}),
    ):
        start_time = time.monotonic()
        result = fn(**kwargs)
        time_taken = f"{time.monotonic() - start_time :.3}:"
        print(f'{time_taken:<6} {result}')
