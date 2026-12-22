---
description: Project architecture, conventions, parity rules, and verification steps for the dual-version Snake Game (Browser + Python Terminal).
---

# Snake Game — Project Guide (`GEMINI.md`)

## Project Overview

A minimal, **zero-dependency** Snake game implemented as two independent, self-contained single-file apps in the workspace root:

- `index.html` — Browser version (HTML5 `<canvas>`, inline CSS, vanilla JS; no build step, no external assets or CDN scripts).
- `snake.py` — Terminal version (Python 3.7+ standard library only: `argparse`, `collections.deque`, `curses`, `random`, `time`; Windows requires `windows-curses`).
- `README.md` — End-user setup, run commands, controls, and rules for both versions.

## Architecture & Key Design Patterns

### 1. Browser Version (`index.html`)
- **Single-file structure**: Dark-theme CSS variables (`:root`), responsive layout (`.app` max-width `520px`, `1:1` `.board-wrap`), and one inline `<script>`.
- **Game loop**: `requestAnimationFrame(loop)` renders every frame (pulsing apple, directional eyes, eat particles) while stepping discrete grid logic only when `now - state.lastTick >= getTickMs()`.
- **State machine**: `state.status` transitions among `"ready" | "playing" | "paused" | "gameover" | "won"`.
- **Grid & speed**: `20×20` (`GRID_SIZE = 20`, `480×480` canvas, `24px` cells). Speed presets (`160ms` Easy, `120ms` Normal, `85ms` Fast) accelerate by `-2ms` per point down to `55ms`.
- **Inputs & persistence**: Keyboard (`Arrows`/`WASD`, `Space`/`P`, `R`, `Enter`), on-screen `.dpad` buttons, and touch swipe (`touchstart`/`touchend`, 20px threshold). High score is stored in `localStorage` under `"snake_best_score"`.

### 2. Python Terminal Version (`snake.py`)
- **Logic / UI separation**: `SnakeGame` (lines 48–137) encapsulates all state and rules without calling `curses` rendering APIs, making it directly importable and testable headlessly. All terminal I/O lives in `init_colors()`, `draw_centered_text()`, `render()`, and `run_game()`.
- **Grid & rendering**: `20×16` logical grid (`GRID_WIDTH = 20`, `GRID_HEIGHT = 16`). Each cell renders 2 characters wide (`::` head, `  ` body, `()` food; ASCII fallbacks `@@`, `##`, `**` when color is unavailable) so cells look roughly square.
- **Speed**: `START_TICK = 0.14s`, accelerating by `-0.003s` per point down to `MIN_TICK = 0.07s`.
- **Input loop**: Uses `stdscr.timeout(15)` with `time.monotonic()` for frame pacing and drains queued keystrokes via `stdscr.nodelay(True)` so rapid keypresses do not lag the loop.
- **CLI flags**: `--wrap` enables wrap-around walls (default is Classic wall-collision mode). Best score is kept in memory for the current session only.

## Core Gameplay Invariants

Preserve these rules across edits in both implementations:

1. **Initial state**: Snake length 3, centered on the board, moving right.
2. **2-step turn buffer**: `turnQueue` / `turn_queue` holds up to 2 pending turns; reject duplicates and 180-degree reversals relative to the last queued turn (or current direction if empty).
3. **Safe tail-chasing**: Moving into the current tail cell is valid on non-eating moves (only check collision against the full snake when `willEat` / `will_eat` is true).
4. **Win condition**: When no empty cells remain for food (`None` / `null`), mark the game as won and end the round cleanly.
5. **Wall modes**: Classic ends the game outside bounds; Wrap wraps coordinates modulo grid dimensions.

## Coding Conventions & Constraints

- **Maintain zero dependencies**: Do not introduce Node tooling, bundlers, external fonts/CDNs, or third-party Python packages. Keep both files runnable directly out of the box.
- **Keep `SnakeGame` headless-testable**: Do not couple `SnakeGame` methods to `stdscr` or `curses` window calls.
- **Defensive browser practices (`index.html`)**:
  - Wrap `localStorage` access in `try/catch` (supports `file://` and restricted storage contexts).
  - Call `.blur()` on `<select>` controls on `change` so `Space` and Arrow keys return immediately to game control.
  - Call `e.preventDefault()` for handled game keys (`Arrows`, `Space`, etc.) to prevent page scrolling.
- **Defensive `curses` practices (`snake.py`)**:
  - Guard window draws with bounds checks and `except curses.error` (see `draw_centered_text`).
  - Handle `curses.KEY_RESIZE` and enforce minimum terminal dimensions (`min_w = max(board_w + 2, 46)`, `min_h = board_h + 4`) with a resize prompt rather than crashing.
  - Always restore `stdscr.timeout(15)` in a `finally:` block after temporarily toggling `nodelay(True)`.
- **Cross-version parity & docs**:
  - When adding controls, modes, or gameplay mechanics, check whether both `index.html` and `snake.py` should be updated (and update `README.md` whenever user-facing controls, modes, or CLI flags change).
  - *Known minor discrepancy*: In `snake.py`, `R` currently restarts only when `game.game_over` is true, whereas `index.html` allows `R` to restart at any time.

## Running & Verification

Because there is no formal test suite yet, verify changes with these checks:

```bash
# 1. Python syntax check
python3 -m py_compile snake.py

# 2. Headless SnakeGame logic smoke test
python3 -c "
import snake
g = snake.SnakeGame(width=6, height=6, wrap=False)
g.queue_direction(snake.LEFT)   # 180-degree reversal ignored
assert not g.turn_queue
g.queue_direction(snake.UP)
g.step()
assert g.direction == snake.UP and not g.game_over
gw = snake.SnakeGame(width=4, height=4, wrap=True)
for _ in range(5):
    gw.step()
assert not gw.game_over
print('SnakeGame smoke test passed')
"

# 3. Manual interactive runs
python3 snake.py
python3 snake.py --wrap

# 4. Browser version (either open directly or serve locally)
open index.html
# or:
python3 -m http.server 8000
```
