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


class NoInstructions(Exception):
    ...


class VolcanoMap:
    def __init__(self, data=TEST_CASE, debug=False):
        self.instructions = self.parse_data(data)
        self.locations = {}
        self.debug = debug

    @staticmethod
    def parse_data(data):
        instructions = {}
        for line in data.splitlines():
            words = line.split()
            base_node = words[0]
            node_inst = instructions.setdefault(base_node, [])

            if 'is at' in line:
                # node = "at", x-coord, y-coord
                node_inst.append(
                    ('at', *[int(x) for x in words[-1].split(',')])
                )

            elif 'is between' in line:
                # node = "between", A, B
                end_one = words[-3]
                end_two = words[-1]
                node_inst.append(['between', end_one, end_two])

                # And because this might be the only definition of A or B:
                #  A = "beyond", B, node
                #  B = "beyond", A, node
                instructions.setdefault(end_one, []).append(
                    ['beyond', end_two, base_node]
                )
                instructions.setdefault(end_two, []).append(
                    ['beyond', end_one, base_node]
                )

            elif 'from' in line:
                # node = A, dx, dy
                from_node = words[-1]
                dx, dy = [int(x) for x in words[2].split(',')]
                node_inst.append([from_node, dx, dy])

                # and because this might be the only definition of A:
                #  A = node, -dx, -dy
                instructions.setdefault(from_node, []).append(
                    [base_node, -dx, -dy]
                )
            else:
                raise ValueError(f'Instructions misparsed: {line}')
        return instructions

    def find_location(self, node, in_use=None):
        # "in_use" is a mapping from a node to a list of nodes whose locations
        # the node is already being used to try to find.  If the current node
        # wants to use node N to calculate its location, but node N is using
        # it in *its* search, continuing would be circular.
        if in_use is None:
            in_use = {}
        if self.debug:
            print(' ' * len(in_use), node, sep='')

        # If we've already found the node's location, we're all set.
        if node in self.locations:
            return self.locations[node]

        # "info" is a list of all instructions we have for this node, where an
        # instruction is a [form, A, B] tuple; "form" indicates the type of
        # instruction, and A and B are the basis of the definition.
        info = self.instructions[node]
        for form, one, two in info:
            try:
                if form == 'at':
                    # From above: "at", x-coordinate, y-coordinate
                    self.locations[node] = (one, two)
                    return self.locations[node]

                elif form == 'between':
                    # From above: "between", node A, node B
                    in_use_for_one = in_use.get(one, [])
                    in_use_for_two = in_use.get(two, ())
                    if node in in_use_for_one or node in in_use_for_two:
                        continue

                    in_use_plus_one = {**in_use, one: [*in_use_for_one, node]}
                    x1, y1 = self.find_location(one, in_use=in_use_plus_one)

                    in_use_plus_two = {**in_use, two: [*in_use_for_two, node]}
                    x2, y2 = self.find_location(two, in_use=in_use_plus_two)

                    halfx = x1 + (x2 - x1) / 2
                    halfy = y1 + (y2 - y1) / 2
                    self.locations[node] = (halfx, halfy)
                    return self.locations[node]

                elif form == 'beyond':
                    # From above: "beyond", node A, node B
                    in_use_for_one = in_use.get(one, [])
                    in_use_for_two = in_use.get(two, ())
                    if node in in_use_for_one or node in in_use_for_two:
                        continue

                    in_use_plus_one = {**in_use, one: [*in_use_for_one, node]}
                    x1, y1 = self.find_location(one, in_use=in_use_plus_one)

                    in_use_plus_two = {**in_use, two: [*in_use_for_two, node]}
                    x2, y2 = self.find_location(two, in_use=in_use_plus_two)

                    dx, dy = x2 - x1, y2 - y1
                    self.locations[node] = (x2 + dx, y2 + dy)
                    return self.locations[node]

                else:
                    # From above: Node A, dx, dy
                    in_use_for_form = in_use.get(form, [])
                    if node in in_use_for_form:
                        continue

                    in_use_plus_form = {**in_use, form: [*in_use_for_form, node]}
                    xf, yf = self.find_location(form, in_use=in_use_plus_form)

                    self.locations[node] = (xf + one, yf + two)
                    return self.locations[node]

            except NoInstructions:
                if self.debug:
                    print('>' * len(in_use), f'fail on {node}', sep='')
                pass

        raise NoInstructions(node)


def part_one(data=TEST_CASE, debug=False):
    volcano = VolcanoMap(data, debug=debug)
    return volcano.find_location('SHOVEL')


def part_two(data, debug=False):
    volcano = VolcanoMap(data, debug=debug)
    return volcano.find_location('X')


if __name__ == '__main__':
    import time
    day = Path(__file__).name[7:9]
    input_file = aoc_util.get_input_file(day)
    with input_file.open() as f:
        DATA = f.read()

    print('Starting:', time.ctime())
    for fn, kwargs in (
        (part_one, {'debug': False}),
        (part_one, {'data': DATA}),
        (part_two, {'data': DATA, 'debug': True}),
    ):
        start_time = time.monotonic()
        result = fn(**kwargs)
        time_taken = f"{time.monotonic() - start_time :.3}:"
        print(f'{time_taken:<6} {result}')
