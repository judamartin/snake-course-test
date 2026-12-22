#!/usr/bin/env python3
"""Simple terminal Snake game using only the Python standard library."""

import argparse
from collections import deque
import curses
import random
import time

# Board size in grid cells (each cell is 2 characters wide for a square look)
GRID_WIDTH = 20
GRID_HEIGHT = 16

# Game speed (seconds per move) — relaxed and beginner-friendly
START_TICK = 0.14
MIN_TICK = 0.07
SPEED_STEP = 0.003

# Direction vectors as (row_delta, col_delta)
UP = (-1, 0)
DOWN = (1, 0)
LEFT = (0, -1)
RIGHT = (0, 1)

KEY_TO_DIRECTION = {
    curses.KEY_UP: UP,
    curses.KEY_DOWN: DOWN,
    curses.KEY_LEFT: LEFT,
    curses.KEY_RIGHT: RIGHT,
    ord("w"): UP,
    ord("W"): UP,
    ord("s"): DOWN,
    ord("S"): DOWN,
    ord("a"): LEFT,
    ord("A"): LEFT,
    ord("d"): RIGHT,
    ord("D"): RIGHT,
}


def is_opposite(dir_a, dir_b):
    """Return True if two directions are exact opposites."""
    return dir_a[0] == -dir_b[0] and dir_a[1] == -dir_b[1]


class SnakeGame:
    """Core game state and rules, independent of terminal rendering."""

    def __init__(self, width=GRID_WIDTH, height=GRID_HEIGHT, wrap=False):
        self.width = width
        self.height = height
        self.wrap = wrap
        self.best_score = 0
        self.reset()

    def reset(self):
        """Start a fresh round."""
        mid_r = self.height // 2
        mid_c = self.width // 2
        # Head is at the left end of the deque (index 0)
        self.snake = deque([(mid_r, mid_c), (mid_r, mid_c - 1), (mid_r, mid_c - 2)])
        self.direction = RIGHT
        self.turn_queue = deque(maxlen=2)
        self.score = 0
        self.game_over = False
        self.won = False
        self.paused = False
        self.food = self._spawn_food()

    @property
    def tick_interval(self):
        """Slightly speed up as the score grows, down to MIN_TICK."""
        return max(MIN_TICK, START_TICK - self.score * SPEED_STEP)

    def queue_direction(self, new_dir):
        """Buffer a turn while preventing 180-degree reversals."""
        reference = self.turn_queue[-1] if self.turn_queue else self.direction
        if new_dir != reference and not is_opposite(new_dir, reference):
            self.turn_queue.append(new_dir)

    def _spawn_food(self):
        """Place food on a random empty cell, or None if the board is full."""
        occupied = set(self.snake)
        empty_cells = [
            (r, c)
            for r in range(self.height)
            for c in range(self.width)
            if (r, c) not in occupied
        ]
        if not empty_cells:
            return None
        return random.choice(empty_cells)

    def step(self):
        """Advance the game by one move."""
        if self.game_over or self.paused:
            return

        if self.turn_queue:
            self.direction = self.turn_queue.popleft()

        head_r, head_c = self.snake[0]
        dr, dc = self.direction
        next_r = head_r + dr
        next_c = head_c + dc

        if self.wrap:
            next_r %= self.height
            next_c %= self.width
        elif not (0 <= next_r < self.height and 0 <= next_c < self.width):
            self.game_over = True
            return

        new_head = (next_r, next_c)
        will_eat = new_head == self.food

        # Moving into the tail's current cell is safe if the snake isn't growing
        body_to_check = self.snake if will_eat else list(self.snake)[:-1]
        if new_head in body_to_check:
            self.game_over = True
            return

        self.snake.appendleft(new_head)

        if will_eat:
            self.score += 1
            if self.score > self.best_score:
                self.best_score = self.score
            self.food = self._spawn_food()
            if self.food is None:
                self.won = True
                self.game_over = True
        else:
            self.snake.pop()


def init_colors():
    """Set up terminal color pairs if supported."""
    if not curses.has_colors():
        return False
    curses.start_color()
    curses.use_default_colors()
    curses.init_pair(1, curses.COLOR_BLACK, curses.COLOR_GREEN)   # Snake body
    curses.init_pair(2, curses.COLOR_BLACK, curses.COLOR_CYAN)    # Snake head
    curses.init_pair(3, curses.COLOR_WHITE, curses.COLOR_RED)     # Food
    curses.init_pair(4, curses.COLOR_YELLOW, -1)                  # Highlights
    curses.init_pair(5, curses.COLOR_WHITE, -1)                   # Standard text
    return True


def draw_centered_text(win, row, text, attr=0):
    """Safely draw text centered horizontally on a curses window."""
    max_y, max_x = win.getmaxyx()
    if 0 <= row < max_y:
        col = max(0, (max_x - len(text)) // 2)
        try:
            win.addnstr(row, col, text, max_x - col - 1, attr)
        except curses.error:
            pass


def render(stdscr, game, use_colors):
    """Draw the header, game board, and footer."""
    stdscr.erase()
    max_y, max_x = stdscr.getmaxyx()

    board_h = game.height + 2
    board_w = game.width * 2 + 2
    min_h = board_h + 4
    min_w = max(board_w + 2, 46)

    if max_y < min_h or max_x < min_w:
        draw_centered_text(stdscr, max_y // 2, "Terminal window too small!")
        draw_centered_text(
            stdscr,
            max_y // 2 + 1,
            f"Please resize to at least {min_w}x{min_h}.",
        )
        stdscr.refresh()
        return

    top = (max_y - (board_h + 3)) // 2
    left = (max_x - board_w) // 2

    mode_label = "Wrap" if game.wrap else "Classic"
    header = f"SNAKE ({mode_label})   Score: {game.score}   Best: {game.best_score}"
    header_attr = curses.color_pair(4) | curses.A_BOLD if use_colors else curses.A_BOLD
    draw_centered_text(stdscr, top, header, header_attr)

    board = stdscr.derwin(board_h, board_w, top + 1, left)
    board.box()

    # Draw food
    if game.food is not None:
        fr, fc = game.food
        if use_colors:
            board.addstr(fr + 1, fc * 2 + 1, "()", curses.color_pair(3) | curses.A_BOLD)
        else:
            board.addstr(fr + 1, fc * 2 + 1, "**")

    # Draw snake body and head
    for idx, (sr, sc) in enumerate(game.snake):
        if idx == 0:
            if use_colors:
                board.addstr(sr + 1, sc * 2 + 1, "::", curses.color_pair(2) | curses.A_BOLD)
            else:
                board.addstr(sr + 1, sc * 2 + 1, "@@")
        else:
            if use_colors:
                board.addstr(sr + 1, sc * 2 + 1, "  ", curses.color_pair(1))
            else:
                board.addstr(sr + 1, sc * 2 + 1, "##")

    # Status overlay
    if game.paused and not game.game_over:
        draw_centered_text(board, board_h // 2, " PAUSED (Press P or Space) ", curses.A_REVERSE)
    elif game.game_over:
        title = " YOU WIN! " if game.won else " GAME OVER "
        draw_centered_text(board, board_h // 2 - 1, title, curses.A_REVERSE | curses.A_BOLD)
        draw_centered_text(board, board_h // 2 + 1, " Press R to restart or Q to quit ", curses.A_REVERSE)

    footer = "Move: Arrows / WASD  |  Pause: P/Space  |  Quit: Q"
    draw_centered_text(stdscr, top + board_h + 2, footer)

    stdscr.refresh()


def run_game(stdscr, wrap=False):
    """Main curses game loop."""
    curses.curs_set(0)
    stdscr.timeout(15)
    stdscr.keypad(True)
    use_colors = init_colors()

    game = SnakeGame(wrap=wrap)
    last_step = time.monotonic()
    render(stdscr, game, use_colors)

    while True:
        needs_render = False
        key = stdscr.getch()

        # Drain any additional buffered keys without blocking
        if key != -1:
            stdscr.nodelay(True)
            try:
                while key != -1:
                    if key in (ord("q"), ord("Q"), 27):  # Q or Esc
                        return
                    if key == curses.KEY_RESIZE:
                        needs_render = True
                    elif key in (ord("p"), ord("P"), ord(" ")) and not game.game_over:
                        game.paused = not game.paused
                        last_step = time.monotonic()
                        needs_render = True
                    elif key in (ord("r"), ord("R")) and game.game_over:
                        game.reset()
                        last_step = time.monotonic()
                        needs_render = True
                    elif key in KEY_TO_DIRECTION and not game.paused and not game.game_over:
                        game.queue_direction(KEY_TO_DIRECTION[key])
                    key = stdscr.getch()
            finally:
                stdscr.timeout(15)

        now = time.monotonic()
        if not game.paused and not game.game_over and now - last_step >= game.tick_interval:
            game.step()
            last_step = now
            needs_render = True

        if needs_render:
            render(stdscr, game, use_colors)


def parse_args():
    parser = argparse.ArgumentParser(description="Play a simple Snake game in your terminal.")
    parser.add_argument(
        "--wrap",
        action="store_true",
        help="Easy mode: pass through walls and appear on the opposite side.",
    )
    return parser.parse_args()


def main():
    args = parse_args()
    try:
        curses.wrapper(run_game, wrap=args.wrap)
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
