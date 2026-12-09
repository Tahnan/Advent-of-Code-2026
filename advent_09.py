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


class Tile:
    def __init__(self, contents):
        self.contents = contents
        self.above = None
        self.below = None
        self.left = None
        self.right = None

    # Grids will be formed in reading order, so we only need two of these
    # (which is good; it keeps us from looping)
    def to_my_left(self, other):
        self.left = other
        other.right = self

    def above_me(self, other):
        self.above = other
        other.below = self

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

        neighbors = {'no': set(), 'maybe': set(), 'yes': set()}
        neighbors[self.get_connection(self.above, 'D')].add('U')
        neighbors[self.get_connection(self.below, 'U')].add('D')
        neighbors[self.get_connection(self.left, 'R')].add('L')
        neighbors[self.get_connection(self.right, 'L')].add('R')
        
        connections = neighbors['yes']
        if len(connections) < 2:
            connections = connections | neighbors['maybe']

        if len(connections) != 2:
            return None

        self.contents, = [conn for conn, dirs in TRACE_CONN.items()
                          if dirs == connections]
        return self.contents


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

    changed = True
    while changed:
        changed = False
        for coord, tile in schematic.items():
            new_content = tile.determine_contents()
            if new_content is not None:
                changed = True
                if debug:
                    print(f'> {coord} = {new_content}')
        if debug:
            for coord, tile in schematic.items():
                board[coord] = tile.contents
            print(board.to_text(sep=''), end='\n\n')

    return microseconds_to_print(schematic)


def part_two(data=TEST_CASE_2, debug=False):
    data = parse_data(data)


if __name__ == '__main__':
    import time
    day = Path(__file__).name[7:9]
    input_file = aoc_util.get_input_file(day)
    with input_file.open() as f:
        DATA = f.read()

    print('Starting:', time.ctime())
    for fn, kwargs in (
        (part_one, {'data': SMALL_TEST_CASE, 'debug': True}),
        (part_one, {}),
        (part_one, {'data': DATA}),
        (part_two, {}),
        (part_two, {'data': DATA}),
    ):
        start_time = time.monotonic()
        result = fn(**kwargs)
        time_taken = f"{time.monotonic() - start_time :.3}:"
        print(f'{time_taken:<6} {result}')
