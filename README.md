# Snake Game (Browser & Python Terminal)

A simple, zero-dependency Snake game available in two versions:

1. **Browser version** (`index.html`) — Play directly in any web browser with Classic/Wrap modes, speed settings, high-score saving, and touch/click controls.
2. **Python terminal version** (`snake.py`) — Play directly in your terminal using Python's built-in `curses` library.

---

## Option 1: Browser Version (Easiest)

Open `index.html` directly in your browser (double-click the file), or run:

```bash
open index.html
```

Or serve it locally with Python:

```bash
python3 -m http.server 8000
```

Then visit `http://localhost:8000`.

### Browser Features
- **Classic (Walls)** and **Easy (Wrap Walls)** modes
- **Easy / Normal / Fast** speed presets
- Persistent **Best Score** saved in `localStorage`
- Keyboard (`Arrows` / `WASD`), on-screen directional pad, and mobile swipe controls

---

## Option 2: Python Terminal Version

### Requirements
- **Python 3.7+**
- **macOS / Linux:** Works out of the box (no installation needed).
- **Windows:** Install `windows-curses` once:
  ```bash
  pip install windows-curses
  ```

### How to Run

Classic mode (hitting a wall ends the game):

```bash
python3 snake.py
```

Easy wrap-around mode (pass through walls to the opposite side):

```bash
python3 snake.py --wrap
```

---

## Controls

| Key | Action |
| --- | --- |
| Arrow keys or `W` `A` `S` `D` | Move snake |
| `P` or `Space` | Pause / Resume |
| `R` | Restart |
| `Q` or `Esc` | Quit (terminal version) |

## Rules

- Eat the red apple to grow longer and score points.
- The snake speeds up slightly as your score increases.
- Avoid running into yourself (and the walls in Classic mode).
