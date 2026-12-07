from collections import Counter
from pathlib import Path

import aoc_util

TEST_CASE = """
A is at 10606,13707
B is +17,-161 from A
C is -91,+60 from D
E is at 10379,13888
G is +0,-0 from H
SHOVEL is between F and C
F is at 9960,13817
D is between E and B
""".strip()

# Replace this if there's a different test case for part 2
TEST_CASE_2 = TEST_CASE


def parse_data(data):
    instructions = {}
    nodes_seen = set()
    for line in data.splitlines():
        words = line.split()
        base_node = words[0]
        node_inst = instructions.setdefault(base_node, [])
        nodes_seen.add(base_node)
        if 'is at' in line:
            node_inst.append(('at', *[int(x) for x in words[-1].split(',')]))
        elif 'is between' in line:
            end_one = words[-3]
            end_two = words[-1]
            node_inst.append(['between', end_one, end_two])
            instructions.setdefault(end_one, []).append(['beyond', end_two, base_node])
            instructions.setdefault(end_two, []).append(['beyond', end_one, base_node])
            nodes_seen.add(end_one)
            nodes_seen.add(end_two)
        elif 'from' in line:
            from_node = words[-1]
            dx, dy = [int(x) for x in words[2].split(',')]
            node_inst.append([from_node, dx, dy])
            instructions.setdefault(from_node, []).append([base_node, -dx,-dy])
            nodes_seen.add(from_node)
        else:
            raise ValueError(f'Instructions misparsed: {line}')
    return instructions


class NoInstructions(Exception):
    ...


def find_location(node, instructions, locations, in_use=None, debug=False):
    if in_use is None:
        in_use = set()
    if debug:
        print(' ' * len(in_use), node, sep='')
    if node in locations:
        return locations[node]
    if node not in instructions:
        raise NoInstructions(node)
    info = instructions[node]
    for form, one, two in info:
        try:
            if form == 'at':
                locations[node] = (one, two)
                return locations[node]
            elif form == 'between':
                if one in in_use or two in in_use:
                    continue
                x1, y1 = find_location(one, instructions, locations,
                                       in_use=in_use | {one}, debug=debug)
                x2, y2 = find_location(two, instructions, locations,
                                       in_use=in_use | {two}, debug=debug)
                halfx = x1 + (x2 - x1) / 2
                halfy = y1 + (y2 - y1) / 2
                locations[node] = (halfx, halfy)
                return locations[node]
            elif form == 'beyond':
                if one in in_use or two in in_use:
                    continue
                x1, y1 = find_location(one, instructions, locations,
                                       in_use=in_use | {one}, debug=debug)
                x2, y2 = find_location(two, instructions, locations,
                                       in_use=in_use | {one}, debug=debug)
                dx, dy = x2 - x1, y2 - y1
                locations[node] = (x2 + dx, y2 + dy)
                return locations[node]
            else:
                if form in in_use:
                    continue
                xfrom, yfrom = find_location(form, instructions, locations,
                                             in_use=in_use | {form}, debug=debug)
                locations[node] = (xfrom + one, yfrom + two)
                return locations[node]
        except NoInstructions:
            if debug:
                print('>' * len(in_use), f'fail on {node}', sep='')
            pass
    raise NoInstructions(node)


def part_one(data=TEST_CASE, debug=False):
    instructions = parse_data(data)
    locations = {}
    return find_location('SHOVEL', instructions, locations)


def part_two(data=TEST_CASE_2, debug=False):
    instructions = parse_data(data)
    locations = {}
    return find_location('X', instructions, locations, debug=debug)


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
        # (part_two, {}),
        (part_two, {'data': DATA, 'debug': True}),
    ):
        start_time = time.monotonic()
        result = fn(**kwargs)
        time_taken = f"{time.monotonic() - start_time :.3}:"
        print(f'{time_taken:<6} {result}')
