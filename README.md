# CircularProgressBar

A CircuitPython circular progress bar for Adafruit boards with displayio. The widget draws a circle with a border; the interior shows progress as a filled arc (0 at top, clockwise). Optional message text can be shown at top, middle, or bottom, centered horizontally.

## Requirements

- **CircuitPython** on an Adafruit board with a display (e.g., PyPortal, CLUE, PyBadge).
- Built-in **displayio** (part of CircuitPython).
- **adafruit_display_shapes**: required for Circle and Arc. Install from the [CircuitPython Library Bundle](https://circuitpython.org/libraries).
- **adafruit_display_text** (optional): required only if you use the optional message text.

## Installation

1. Download or clone this repository.
2. Copy the **`circular_progress_bar`** folder onto your board’s CIRCUITPY drive (e.g. `CIRCUITPY/lib/` or next to `code.py`).
3. Copy **adafruit_display_shapes** from the CircuitPython Library Bundle. If you use the message feature, also copy **adafruit_display_text** (and its dependencies).

Your layout should look like:

```
CIRCUITPY/
  code.py
  lib/
    circular_progress_bar/
      __init__.py
    adafruit_display_shapes/
      ...
    adafruit_display_text/   # optional, for message text
      ...
```

## Quick Start

```python
import board
import displayio
from circular_progress_bar import CircularProgressBar

display = board.DISPLAY
splash = displayio.Group()

# Create progress bar (uses defaults: 32x32 or display min size)
bar = CircularProgressBar(display=display)

# Place it and add to the display
bar.set_position(10, 10)
splash.append(bar.group)
display.root_group = splash

# Update progress (0.0 to 1.0)
bar.set_progress(0.75)
```

## Constructor Parameters

All parameters are optional and can be overridden:

| Parameter           | Default   | Description |
|--------------------|-----------|-------------|
| `display`          | `None`    | Display object (e.g. `board.DISPLAY`). Used to infer size when `width`/`height` are not given. |
| `width`            | see below | Widget width in pixels. With `height` omitted, uses `min(display.width, display.height)` or 32. |
| `height`           | see below | Widget height in pixels. With `width` omitted, same as `width`. |
| `border_px`        | `1`       | Thickness of the circle border in pixels. |
| `background_color`| `0x000000`| Color for area outside the circle. `0xRRGGBB` or `(r, g, b)` 0–255. |
| `border_color`     | `0xFFFFFF`| Color of the circle border. |
| `filled_color`     | `0x00FF00`| Color of the progress (filled) arc. |
| `unfilled_color`   | `0x404040`| Color of the unfilled portion of the circle. |
| `message`          | `None`    | Optional text to show inside the circle. `None` for no text. |
| `message_location` | `"middle"`| One of `MSG_TOP`, `MSG_MIDDLE`, `MSG_BOTTOM`. |

## Message Position Constants

Import and use these for `message_location`:

```python
from circular_progress_bar import MSG_TOP, MSG_MIDDLE, MSG_BOTTOM
```

- **`MSG_TOP`** — Message at top of the circle, centered horizontally.
- **`MSG_MIDDLE`** — Message in the center (default).
- **`MSG_BOTTOM`** — Message at bottom, centered horizontally.

## Methods

### Getters / properties

- **`progress`** — Current progress from `0.0` to `1.0`.
- **`group`** — The displayio `Group` to add to your display (e.g. `splash.append(bar.group)`).
- **`width`** / **`height`** — Widget size in pixels.

### Setters

- **`set_progress(value)`** — Set progress; `value` is clamped to 0.0–1.0.
- **`set_message(text)`** — Set or clear the optional message. `None` clears it.
- **`set_message_location(location)`** — Set message position: `MSG_TOP`, `MSG_MIDDLE`, or `MSG_BOTTOM`.
- **`set_background_color(color)`** — Set background color (`0xRRGGBB` or `(r, g, b)`).
- **`set_border_color(color)`** — Set border color.
- **`set_filled_color(color)`** — Set filled arc color.
- **`set_unfilled_color(color)`** — Set unfilled arc color.
- **`set_position(x, y)`** — Set the (x, y) position of the widget on the display.

## Example with Custom Options

```python
import board
import displayio
from circular_progress_bar import CircularProgressBar, MSG_TOP

display = board.DISPLAY
splash = displayio.Group()

bar = CircularProgressBar(
    display=display,
    width=120,
    height=120,
    border_px=3,
    background_color=0x101020,
    border_color=0x8080A0,
    filled_color=0x0088FF,
    unfilled_color=0x303050,
    message="Loading...",
    message_location=MSG_TOP,
)

bar.set_position(display.width // 2 - 60, display.height // 2 - 60)
splash.append(bar.group)
display.root_group = splash

bar.set_progress(0.5)
# Later: bar.set_progress(bar.progress + 0.1)
```

A full PyPortal demo that overrides all defaults and animates progress is in **`code.py`** in this repository.

## License

MIT (SPDX-License-Identifier: MIT)

---

**Disclaimer:** This code was created using Cursor AI. Review and test it for your use case before relying on it in production.
