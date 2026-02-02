# PyPortal demonstration for CircularProgressBar
# Overrides all default values. Copy circular_progress_bar folder and this file to the board.

"""
PyPortal demo for CircularProgressBar.

Creates a circular progress bar with every default overridden (size, border,
colors, message, message location), centers it on the display, animates
progress 0->100%, then demonstrates setters for message, location, and colors.
Requires: circular_progress_bar package, adafruit_display_text (for message).
"""

import board
import displayio
import time
from circular_progress_bar import (
    CircularProgressBar,
    MSG_TOP,
    MSG_MIDDLE,
    MSG_BOTTOM,
)

# PyPortal display: 320 x 240
display = board.DISPLAY
splash = displayio.Group()

# Create progress bar with every default overridden for PyPortal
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

# Center the progress bar on the 320x240 display
bar.set_position(display.width // 2 - 60, display.height // 2 - 60)
splash.append(bar.group)
display.root_group = splash

# Animate progress 0 -> 100%
for i in range(101):
    bar.set_progress(i / 100.0)
    time.sleep(0.05)

# Demo setters: change message and location
bar.set_message("Done!")
bar.set_message_location(MSG_MIDDLE)
time.sleep(1.5)

bar.set_message("Tap to continue")
bar.set_message_location(MSG_BOTTOM)
bar.set_filled_color(0x00FF88)
bar.set_border_color(0xFFFFFF)
time.sleep(2.0)

# Show current progress via getter
bar.set_message("Progress: {:.0%}".format(bar.progress))
bar.set_message_location(MSG_MIDDLE)
while True:
    time.sleep(1)
