# CircularProgressBar - A CircuitPython circular progress bar for Adafruit displays
# SPDX-License-Identifier: MIT

"""Circular progress bar for Adafruit boards with displayio.

This module provides:

- CircularProgressBar: A circular progress bar widget for displayio.

Use with any board that provides a display (e.g., PyPortal, CLUE). Add the
widget's group to your display and call set_progress() to update. Optional
message text can be shown at top, middle, or bottom, centered horizontally.
"""

import displayio
from displayio import Group

try:
    from typing import Optional, Tuple, Union
except ImportError:
    pass

# Message position constants
MSG_TOP = "top"
MSG_MIDDLE = "middle"
MSG_BOTTOM = "bottom"

# Default colors (RGB as 0xRRGGBB)
DEFAULT_BACKGROUND = 0x000000
DEFAULT_BORDER = 0xFFFFFF
DEFAULT_FILLED = 0x00FF00
DEFAULT_UNFILLED = 0x404040
DEFAULT_BORDER_PX = 1
DEFAULT_SIZE = 32


def _rgb_to_hex(rgb: Tuple[int, int, int]) -> int:
    """Convert an RGB tuple to a 24-bit hex color.

    Args:
        rgb: Tuple of (red, green, blue), each 0-255.

    Returns:
        Integer color as 0xRRGGBB.
    """
    r, g, b = rgb
    return (r << 16) | (g << 8) | b


def _hex_to_rgb(hex_color: int) -> Tuple[int, int, int]:
    """Convert a 24-bit hex color to an RGB tuple.

    Args:
        hex_color: Color as 0xRRGGBB.

    Returns:
        Tuple of (red, green, blue), each 0-255.
    """
    return ((hex_color >> 16) & 0xFF, (hex_color >> 8) & 0xFF, hex_color & 0xFF)


class CircularProgressBar:
    """Circular progress bar for Adafruit boards with displayio.

    Draws a circle with a border; the interior shows progress as a filled arc
    (0 at top, clockwise). Optional message text can be placed at top, middle,
    or bottom, centered horizontally. Add ``.group`` to your display and use
    ``set_position(x, y)`` to place it.
    """

    def __init__(
        self,
        display=None,
        *,
        width: Optional[int] = None,
        height: Optional[int] = None,
        border_px: int = DEFAULT_BORDER_PX,
        background_color: Union[int, Tuple[int, int, int]] = DEFAULT_BACKGROUND,
        border_color: Union[int, Tuple[int, int, int]] = DEFAULT_BORDER,
        filled_color: Union[int, Tuple[int, int, int]] = DEFAULT_FILLED,
        unfilled_color: Union[int, Tuple[int, int, int]] = DEFAULT_UNFILLED,
        message: Optional[str] = None,
        message_location: str = MSG_MIDDLE,
    ):
        """Initialize the circular progress bar.

        Args:
            display: Display object (e.g. board.DISPLAY). Used to infer size
                when width/height are not given.
            width: Widget width in pixels. If None with height, uses display
                min dimension or DEFAULT_SIZE.
            height: Widget height in pixels. If None with width, uses display
                min dimension or DEFAULT_SIZE.
            border_px: Thickness of the circle border in pixels.
            background_color: Color for area outside the circle. 0xRRGGBB or
                (r, g, b) 0-255.
            border_color: Color of the circle border. 0xRRGGBB or (r, g, b).
            filled_color: Color of the progress arc. 0xRRGGBB or (r, g, b).
            unfilled_color: Color of the unfilled arc. 0xRRGGBB or (r, g, b).
            message: Optional text to show inside the circle. None for no text.
            message_location: One of MSG_TOP, MSG_MIDDLE, MSG_BOTTOM. Ignored
                if message is None.
        """
        self._display = display
        self._border_px = max(0, border_px)

        # Resolve width/height: explicit > display min > default
        if width is not None and height is not None:
            self._width = max(2, width)
            self._height = max(2, height)
        elif display is not None and hasattr(display, "width") and hasattr(display, "height"):
            size = min(display.width, display.height)
            self._width = size
            self._height = size
        else:
            self._width = DEFAULT_SIZE
            self._height = DEFAULT_SIZE

        self._progress = 0.0  # 0.0 to 1.0

        # Normalize colors to 0xRRGGBB
        self._background_color = background_color if isinstance(background_color, int) else _rgb_to_hex(background_color)
        self._border_color = border_color if isinstance(border_color, int) else _rgb_to_hex(border_color)
        self._filled_color = filled_color if isinstance(filled_color, int) else _rgb_to_hex(filled_color)
        self._unfilled_color = unfilled_color if isinstance(unfilled_color, int) else _rgb_to_hex(unfilled_color)

        self._message = message
        self._message_location = message_location

        from adafruit_display_shapes.rect import Rect
        from adafruit_display_shapes.circle import Circle
        from adafruit_display_shapes.arc import Arc

        w, h = self._width, self._height
        cx, cy = w // 2, h // 2
        outer_r = int(min(w, h) / 2)
        inner_r = max(1, outer_r - self._border_px)  # Arc needs radius >= 1
        self._outer_r = outer_r
        self._inner_r = inner_r
        self._cx = cx
        self._cy = cy

        self._group = Group()
        self._background_rect = Rect(0, 0, w, h, fill=self._background_color, outline=None)
        self._group.append(self._background_rect)

        # Subgroup at (cx, cy) so arcs are centered; arcs use radius from center
        self._arcs_group = Group()
        self._arcs_group.x = cx
        self._arcs_group.y = cy

        ARC_SEGMENTS = 36
        self._unfilled_arc = Arc(
            radius=inner_r,
            angle=360,
            direction=270,
            segments=ARC_SEGMENTS,
            arc_width=inner_r,
            outline=None,
            fill=self._unfilled_color,
        )
        self._filled_arc = Arc(
            radius=inner_r,
            angle=0,
            direction=90,
            segments=ARC_SEGMENTS,
            arc_width=inner_r,
            outline=None,
            fill=self._filled_color,
        )
        self._arcs_group.append(self._unfilled_arc)
        self._arcs_group.append(self._filled_arc)
        self._group.append(self._arcs_group)

        self._border_circle = Circle(
            cx, cy, outer_r,
            fill=None,
            outline=self._border_color,
            stroke=self._border_px,
        )
        self._group.append(self._border_circle)

        self._label = None
        if message:
            self._create_label()
        self._redraw()

    def _create_label(self) -> None:
        """Create the optional message label and add it to the group."""
        try:
            from adafruit_display_text import label
            import terminalio
        except ImportError:
            return
        text = self._message or ""
        self._label = label.Label(terminalio.FONT, text=text, color=0xFFFFFF)
        self._update_label_position()
        if self._label and self._label not in self._group:
            self._group.append(self._label)

    def _update_label_position(self) -> None:
        if not self._label:
            return
        # Center horizontally; vertical position by message_location
        self._label.anchor_point = (0.5, 0.5)
        mid_x = self._width // 2
        mid_y = self._height // 2
        label_h = self._label.bounding_box[3] if self._label.bounding_box else 10
        if self._message_location == MSG_TOP:
            self._label.anchored_position = (mid_x, label_h // 2)
        elif self._message_location == MSG_BOTTOM:
            self._label.anchored_position = (mid_x, self._height - label_h // 2)
        else:
            self._label.anchored_position = (mid_x, mid_y)

    def _redraw(self) -> None:
        """Update arc angles for current progress. Border and arcs use display shapes."""
        progress = max(0.0, min(1.0, self._progress))
        fill_angle = 360.0 * progress  # 0 at top, clockwise

        # Filled arc: from top (90°) clockwise by fill_angle. Arc uses midpoint direction.
        if fill_angle <= 0:
            self._filled_arc.angle = 0
            self._filled_arc.fill = None
        else:
            self._filled_arc.fill = self._filled_color
            self._filled_arc.angle = fill_angle
            self._filled_arc.direction = 90 - fill_angle / 2

        # Unfilled arc: the rest of the circle.
        unfill_angle = 360.0 - fill_angle
        if unfill_angle <= 0:
            self._unfilled_arc.angle = 0
            self._unfilled_arc.fill = None
        else:
            self._unfilled_arc.fill = self._unfilled_color
            self._unfilled_arc.angle = unfill_angle
            self._unfilled_arc.direction = 270 - fill_angle / 2

    # --- Getters / properties ---

    @property
    def progress(self) -> float:
        """Return the current progress from 0.0 to 1.0.

        Returns:
            Progress value in the range 0.0 (empty) to 1.0 (full).
        """
        return self._progress

    @property
    def group(self) -> Group:
        """Return the displayio Group to add to the display.

        Returns:
            Group containing the progress bar bitmap and optional label.
            Append to display.root_group or your splash group, then use
            set_position(x, y) to place it.
        """
        return self._group

    @property
    def width(self) -> int:
        """Return the widget width in pixels.

        Returns:
            Width in pixels.
        """
        return self._width

    @property
    def height(self) -> int:
        """Return the widget height in pixels.

        Returns:
            Height in pixels.
        """
        return self._height

    # --- Setters ---

    def set_progress(self, value: float) -> None:
        """Set progress from 0.0 to 1.0."""
        self._progress = max(0.0, min(1.0, value))
        self._redraw()

    def set_message(self, text: Optional[str]) -> None:
        """Set or clear the message. None clears the message."""
        self._message = text
        if self._label:
            if text is None or text == "":
                if self._label in self._group:
                    self._group.remove(self._label)
                self._label = None
            else:
                self._label.text = text
                self._update_label_position()
        elif text:
            self._create_label()

    def set_message_location(self, location: str) -> None:
        """Set the vertical position of the message text.

        Args:
            location: One of MSG_TOP, MSG_MIDDLE, or MSG_BOTTOM. Other values
                are ignored.
        """
        if location not in (MSG_TOP, MSG_MIDDLE, MSG_BOTTOM):
            return
        self._message_location = location
        self._update_label_position()

    def set_background_color(self, color: Union[int, Tuple[int, int, int]]) -> None:
        """Set the color for the area outside the circle.

        Args:
            color: 0xRRGGBB or tuple (r, g, b) with values 0-255.
        """
        self._background_color = color if isinstance(color, int) else _rgb_to_hex(color)
        self._background_rect.fill = self._background_color

    def set_border_color(self, color: Union[int, Tuple[int, int, int]]) -> None:
        """Set the color of the circle border.

        Args:
            color: 0xRRGGBB or tuple (r, g, b) with values 0-255.
        """
        self._border_color = color if isinstance(color, int) else _rgb_to_hex(color)
        self._border_circle.outline = self._border_color

    def set_filled_color(self, color: Union[int, Tuple[int, int, int]]) -> None:
        """Set the color of the progress (filled) arc.

        Args:
            color: 0xRRGGBB or tuple (r, g, b) with values 0-255.
        """
        self._filled_color = color if isinstance(color, int) else _rgb_to_hex(color)
        if self._filled_arc.fill is not None:
            self._filled_arc.fill = self._filled_color

    def set_unfilled_color(self, color: Union[int, Tuple[int, int, int]]) -> None:
        """Set the color of the unfilled portion of the circle.

        Args:
            color: 0xRRGGBB or tuple (r, g, b) with values 0-255.
        """
        self._unfilled_color = color if isinstance(color, int) else _rgb_to_hex(color)
        if self._unfilled_arc.fill is not None:
            self._unfilled_arc.fill = self._unfilled_color

    def set_position(self, x: int, y: int) -> None:
        """Set the position of the progress bar on the display.

        Args:
            x: Horizontal position in pixels (left edge of the widget).
            y: Vertical position in pixels (top edge of the widget).
        """
        self._group.x = x
        self._group.y = y
