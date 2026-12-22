# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Overview

Two independent, zero-dependency implementations of Snake: `index.html` (browser; HTML, CSS and JS in one file) and `snake.py` (terminal; Python 3.7+ standard library `curses`). They share no code. There is no build step, linter config, or test suite.

## Commands

```bash
open index.html                # play the browser version
python3 -m http.server 8000    # or serve it at http://localhost:8000

python3 snake.py               # terminal version, Classic mode (walls end the game)
python3 snake.py --wrap        # pass through walls
```

The terminal version needs a real TTY of at least 46x22. On Windows, first run `pip install windows-curses`.

`SnakeGame` has no terminal dependency, so rules can be checked headlessly:

```bash
python3 -c "from snake import SnakeGame; g = SnakeGame(wrap=True); g.step(); print(g.snake, g.score)"
```

## Architecture

**The game rules are duplicated.** A rule change usually has to be made in both `SnakeGame` (`snake.py`) and the `state` functions in `index.html` (`step`, `queueTurn`, `spawnFood`, `resetGame`). Behaviour both versions maintain:

- Turns go through a queue of at most 2. Each new turn is checked against the last *queued* direction, not the current one, so fast key presses cannot reverse the snake into itself.
- Moving into the tail's current cell is legal unless the snake is eating on that move.
- Food spawns only on empty cells; when none remain, the player wins.
- The snake's head is at index 0.

**Intentional or existing differences:**

| | `snake.py` | `index.html` |
| --- | --- | --- |
| Coordinates | `(row, col)` tuples | `{x, y}` objects |
| Board | 20 wide x 16 high, each cell 2 characters wide | 20 x 20 on a 480px canvas |
| Status | `paused` / `game_over` / `won` booleans | single `state.status` string: `ready`, `playing`, `paused`, `gameover`, `won` |
| Full turn queue | drops the oldest turn (`deque(maxlen=2)`) | ignores the new turn |
| Speed | `START_TICK`, `SPEED_STEP`, `MIN_TICK` (seconds) | speed dropdown value minus 2ms per point, 55ms floor (`getTickMs`) |
| Best score | in memory only | `localStorage` key `snake_best_score` |
| `R` key | restarts only after game over | restarts at any time |

**Loops:** both separate game ticks from drawing. `run_game` polls input every 15ms and renders only when something changed. The browser `loop` redraws every animation frame (food pulse and particles are animated in `draw`) and calls `step` only when a tick is due. When resuming or restarting, reset `last_step` / `state.lastTick`, or the snake moves immediately.

In the browser, `state.direction` and turns are compared by reference, so always pass the `DIRS` constants rather than new objects.
