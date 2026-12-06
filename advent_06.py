from collections import defaultdict
from pathlib import Path

import aoc_util
from grid_util import Grid, turn_cw, move

TEST_CASE = """
7-8
6-9,8
1-4,6
5-7,6,2
9-2,4
3-1
8-3
""".strip()

# Replace this if there's a different test case for part 2
TEST_CASE_2 = TEST_CASE


def parse_data(data):
    manual = defaultdict(set)
    for line in data.splitlines():
        given, rest = line.split('-')
        rest = rest.split(',')
        for r in rest:
            manual[given].add(r)
            manual[r].add(given)
    return dict(manual)


def part_one(data=TEST_CASE, debug=False):
    manual = parse_data(data)
    size = len(manual) ** .5
    assert size == int(size)
    size = int(size)
    assert size % 2 == 1
    grid = Grid.from_dimensions(size, size)
    center = (size // 2, size // 2)
    for corner, connections in manual.items():
        if len(connections) == 2:
            # then it really is a corner
            break
    else:
        raise ValueError('Your manual is broken')

    # Doesn't matter which corner or which orientation
    grid[0, 0] = corner
    grid[1, 0], grid[0, 1] = connections
    placed = {corner, *connections}
    diagonal = 1

    # go through (0, x), (1, x - 1), ..., (x - 1, 1), (x, 0)
    while True:
        # this will need fixing when we have to go through the whole grid
        one_conn = manual[grid[(0, diagonal)]] - placed
        two_conn = manual[grid[(1, diagonal - 1)]] - placed
        only_one, = one_conn - two_conn
        grid[(0, diagonal + 1)] = only_one
        placed.add(only_one)
        for i in range(diagonal, -1, -1):
            only_one, = manual[grid[(diagonal - i, i)]] - placed
            grid[(diagonal - i + 1, i)] = only_one
            placed.add(only_one)
        if grid[center]:
            return grid[center]
        diagonal += 1


def part_two(data=TEST_CASE_2, debug=False):
    manual = parse_data(data)
    size = len(manual) ** .5 - 1
    assert size == int(size)
    size = int(size)
    assert size % 2 == 0

    grid = Grid.from_dimensions(size + 1, size + 1)
    for corner, connections in manual.items():
        if len(connections) == 2:
            # then it really is a corner
            break
    else:
        raise ValueError('Your manual is broken')

    # Doesn't matter which corner or which orientation
    grid[0, 0] = corner
    grid[1, 0], grid[0, 1] = connections
    placed = {corner, *connections}

    # First half: like part one
    for diagonal in range(1, size):
        one_conn = manual[grid[(0, diagonal)]] - placed
        two_conn = manual[grid[(1, diagonal - 1)]] - placed
        only_one, = one_conn - two_conn
        grid[(0, diagonal + 1)] = only_one
        placed.add(only_one)
        for i in range(diagonal, -1, -1):
            only_one, = manual[grid[(diagonal - i, i)]] - placed
            grid[(diagonal - i + 1, i)] = only_one
            placed.add(only_one)

    if debug:
        print(grid.to_text(sep='\t'))
        print(placed)

    # diag 0: (0, 0)
    # diag 1: (1, 0) (0, 1)
    # diag 2: (2, 0) (1, 1) (0, 2)
    # diag 3: (2, 1) (1, 2)
    # diag 4: (2, 2)
    # Second half: even shorter
    for diagonal in range(size, size * 2):
        for i in range(0, 2 * size - diagonal):
            only_one, = manual[grid[(size - i, diagonal - size + i)]] - placed
            grid[(size - i, diagonal - size + i + 1)] = only_one
            placed.add(only_one)
            if debug:
                print((size - i, diagonal - size + i + 1), '=', only_one)

    if debug:
        print('final:')
        print(grid.to_text(sep='\t'))

    # Now: orient properly
    tx1, ty1 = 47, 30
    tx2, ty2 = 29, 59
    tx3, ty3 = 56, 35

    invertigrid = {x: y for y, x in grid.items()}

    locations = {1: invertigrid['1'], 2: invertigrid['2'],
                 3: invertigrid['3'], 2026: invertigrid['2026']}

    # Translate to get "1" in the right place
    curx1, cury1 = locations[1]
    displace_x, displace_y = tx1 - curx1, ty1 - cury1
    locations = {label: move(loc, (displace_x, displace_y))
                 for label, loc in locations.items()}
    print('Translation:', (displace_x, displace_y))

    # Rotate to get "2" in the right place
    rotations = 0
    curx1, cury1 = locations[1]
    curx2, cury2 = locations[2]
    x1_to_2, y1_to_2 = curx2 - curx1, cury2 - cury1
    while (curx2, cury2) != (tx2, ty2):
        rotations += 1
        if rotations >= 4:
            raise RuntimeError('Rotations are wrong')
        x1_to_2, y1_to_2 = turn_cw((x1_to_2, y1_to_2))
        curx2, cury2 = curx1 + x1_to_2, cury1 + y1_to_2
    locations[2] = (curx2, cury2)
    for label in (3, 2026):
        labx, laby = locations[label]
        x1_to_lab, y1_to_lab = labx - curx1, laby - cury1
        for _ in range(rotations):
            x1_to_lab, y1_to_lab = turn_cw((x1_to_lab, y1_to_lab))
        locations[label] = (curx1 + x1_to_lab, cury1 + y1_to_lab)
    print('Rotation:', rotations)

    # Flip along 1-to-2 axis to get 3 in the right place
    curx1, cury1 = locations[1]
    curx2, cury2 = locations[2]
    curx3, cury3 = locations[3]

    if (curx3, cury3) == (tx3, ty3):
        print('No flip')
        return locations[2026]

    midx = curx1 + (curx1 - curx2) / 2
    midy = cury1 + (cury1 - cury2) / 2
    x3_to_mid, y3_to_mid = midx - curx3, midy - cury3
    curx3, cury3 = move((curx3, cury3), (x3_to_mid, y3_to_mid), 2)
    if (curx3, cury3) != (tx3, ty3):
        raise RuntimeError('Flipping does not work')

    print('Flip')
    return move(locations[2026], (x3_to_mid, y3_to_mid), 2)


if __name__ == '__main__':
    import time
    day = Path(__file__).name[7:9]
    input_file = aoc_util.get_input_file(day)
    with input_file.open() as f:
        DATA = f.read()

    print('Starting:', time.ctime())
    for fn, kwargs in (
        (part_one, {'debug': True}),
        (part_one, {'data': DATA}),
        # (part_two, {'debug': True}),
        (part_two, {'data': DATA}),
    ):
        start_time = time.monotonic()
        result = fn(**kwargs)
        time_taken = f"{time.monotonic() - start_time :.3}:"
        print(f'{time_taken:<6} {result}')
