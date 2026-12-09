import itertools
from pathlib import Path

import aoc_util
from grid_util import Grid

SMALL_TEST_CASE = """
...#..
......
F...F.
L..7..
......
...#..
""".strip()

TEST_CASE = """
..........
.|.F..|...
..|....-..
...L.F-..J
L...#...-.
.....-...|
..7#L..|..
|.........
..||..-.-.
..........
""".strip()

# Replace this if there's a different test case for part 2
TEST_CASE_2 = TEST_CASE

TRACES = {'|': 2, '-': 3, 'F': 5, '7': 7, 'L': 11, 'J': 13}
TRACE_CONN = {'|': {'U', 'D'}, '-': {'L', 'R'}, 'F': {'D', 'R'},
              '7': {'D', 'L'}, 'L': {'U', 'R'}, 'J': {'U', 'L'}}
TRACE_TO_PRETTY = {'#': ' ', '.': '.', '|': '│', '-': '─',
                   'F': '┌', '7': '┐', 'L': '└', 'J': '┘'}


class ImpossibleState(ValueError):
    pass


class Tile:
    def __init__(self, contents):
        self.contents = contents
        self.above = None
        self.below = None
        self.left = None
        self.right = None

        # Provisional is a stack: if a new provisional loop has to start
        # within a provisional loop, the tile puts its current contents onto
        # the stack; when a provisional loop fails, it pops the most recent
        # element off the stack.  (That's a stack, right?  I never took CS.)
        self.provisional = []

    # Grids will be formed in reading order, so we only need two of these
    # (which is good; it keeps us from looping)
    def to_my_left(self, other):
        self.left = other
        other.right = self

    def above_me(self, other):
        self.above = other
        other.below = self

    # If we have to start or revert a guess, let it propagate through the system
    def start_provisional(self):
        self.provisional.append(self.contents)
        if self.right is not None:
            self.right.start_provisional()
        if self.left is None and self.below is not None:
            self.below.start_provisional()

    def revert_provisional(self):
        if self.provisional:
            self.contents = self.provisional.pop()
        if self.right is not None:
            self.right.revert_provisional()
        if self.left is None and self.below is not None:
            self.below.revert_provisional()

    def generate_possible_contents(self):
        neighbors = self.get_neighbor_connections()
        if neighbors['yes']:
            possible = itertools.product(neighbors['yes'], neighbors['maybe'])
        else:
            possible = itertools.combinations(neighbors['maybe'], 2)
        for pair in possible:
            contents, = [conn for conn, dirs in TRACE_CONN.items()
                         if dirs == set(pair)]
            yield contents

    @staticmethod
    def get_connection(other, its_dir_to_me):
        if other is None:
            return 'no'
        contents = other.contents
        if contents == '#':
            return 'no'
        if contents == '.':
            return 'maybe'
        return 'yes' if its_dir_to_me in TRACE_CONN[contents] else 'no'

    def determine_contents(self):
        if self.contents != '.':
            return None

        neighbors = self.get_neighbor_connections()

        if len(neighbors['yes']) > 2:
            raise ImpossibleState('Too many yesses')
        if len(neighbors['no']) > 2:
            raise ImpossibleState('Too many nos')

        connections = neighbors['yes']
        if len(connections) < 2:
            connections = connections | neighbors['maybe']

        if len(connections) != 2:
            return None

        self.contents, = [conn for conn, dirs in TRACE_CONN.items()
                          if dirs == connections]
        return self.contents

    def get_neighbor_connections(self):
        neighbors = {'no': set(), 'maybe': set(), 'yes': set()}
        neighbors[self.get_connection(self.above, 'D')].add('U')
        neighbors[self.get_connection(self.below, 'U')].add('D')
        neighbors[self.get_connection(self.left, 'R')].add('L')
        neighbors[self.get_connection(self.right, 'L')].add('R')
        return neighbors


def copy_schematic_to_board(schematic, prettify=False):
    board = Grid(schematic)
    for coord, tile in board.items():
        contents = tile.contents
        if prettify:
            contents = TRACE_TO_PRETTY[contents]
        board[coord] = contents
    return board


def microseconds_to_print(grid):
    total = 0
    for (row, col), tile in grid.items():
        cost = TRACES.get(tile.contents, 0)
        factor = 1 + row + 1000 * col
        total += cost * factor
    return total


def parse_data(data):
    return Grid.from_text(data)


def part_one(data=TEST_CASE, debug=False):
    board = parse_data(data)
    schematic = build_schematic(board)
    fill_schematic(schematic)
    return microseconds_to_print(schematic)


def fill_schematic(schematic):
    # Returns nothing--updates schematic's tiles in place
    changed = True
    while changed:
        changed = False
        for coord, tile in schematic.items():
            new_content = tile.determine_contents()
            if new_content is not None:
                changed = True


def build_schematic(board):
    schematic = {}
    for (row, col), content in board.items():
        tile = Tile(content)
        schematic[(row, col)] = tile
        left = schematic.get((row, col - 1))
        if left:
            tile.to_my_left(left)
        above = schematic.get((row - 1, col))
        if above:
            tile.above_me(above)
    return schematic


def fill_entire_schematic(schematic):
    # Returns nothing--updates schematic's tiles in place
    changed = True
    while changed:
        changed = False
        for coord, tile in schematic.items():
            new_content = tile.determine_contents()
            if new_content is not None:
                check_for_closed_loop(schematic, tile)
                changed = True

    for tile in schematic.values():
        if tile.contents == '.':
            break
    else:
        return
    for possibility in tile.generate_possible_contents():
        schematic[(0, 0)].start_provisional()
        tile.contents = possibility
        try:
            fill_entire_schematic(schematic)
            return
        except ImpossibleState:
            schematic[(0, 0)].revert_provisional()
    raise ImpossibleState('No valid loop found')


def check_for_closed_loop(schematic, start):
    if not any(t.contents == '.' for t in schematic.values()):
        # ...then we've placed the last tile, and if we didn't have multiple
        # loops before, we certainly don't now.
        return

    # Given that we haven't placed the last tile: if this tile is part of a
    # loop, raise an error.
    came_from = min(TRACE_CONN[start.contents])
    current = start
    started = False
    while not started or current is not start:
        started = True
        if current.contents == '.':
            # Then we've run off the edge, so we don't have a loop
            return
        new_direction, = TRACE_CONN[current.contents] - {came_from}
        if new_direction == 'U':
            current = current.above
            came_from = 'D'
        elif new_direction == 'D':
            current = current.below
            came_from = 'U'
        elif new_direction == 'L':
            current = current.left
            came_from = 'R'
        elif new_direction == 'R':
            current = current.right
            came_from = 'L'
        else:
            raise ValueError('We are so lost.')
    # If we got here--i.e., current is start--then we closed the loop.
    raise ImpossibleState('Multiple loops.')


def part_two(data=TEST_CASE_2, debug=False):
    board = parse_data(data)
    schematic = build_schematic(board)
    try:
        fill_entire_schematic(schematic)
    except Exception:
        if debug:
            board = copy_schematic_to_board(schematic, prettify=True)
            print(board.to_text(sep=''), end='\n\n')
        raise
    return microseconds_to_print(schematic)


if __name__ == '__main__':
    import time
    day = Path(__file__).name[7:9]
    input_file = aoc_util.get_input_file(day)
    with input_file.open() as f:
        DATA = f.read()

    print('Starting:', time.ctime())
    for fn, kwargs in (
        (part_one, {'data': SMALL_TEST_CASE}),
        (part_one, {}),
        (part_one, {'data': DATA}),
        (part_two, {'data': SMALL_TEST_CASE, 'debug': True}),
        (part_two, {'debug': True}),
        (part_two, {'data': DATA}),
    ):
        start_time = time.monotonic()
        result = fn(**kwargs)
        time_taken = f"{time.monotonic() - start_time :.3}:"
        print(f'{time_taken:<6} {result}')
