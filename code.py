# SPDX-FileCopyrightText: 2020 John Park for Adafruit Industries
#
# SPDX-License-Identifier: MIT

import time
import board
from adafruit_matrixportal.matrixportal import MatrixPortal

# --- Configuration ---
EVENT_YEAR = 2025  # UPDATE THE YEAR
EVENT_MONTH = 10
EVENT_DAY = 31
EVENT_HOUR = 17
EVENT_MINUTE = 0

FRAME_DURATION = 3  # Seconds to show each static frame
SCROLL_SPEED = 0.03 # Adjust for faster/slower scrolling

# Add your custom message identifier to the end of the list
FRAMES = (
    "bmps/jack.bmp",
    "DAYS",
    "bmps/ghost.bmp",
    "HOURS",
    "bmps/bats.bmp",
    "MINUTES",
    "bmps/skull.bmp",
    "bmps/halloween.bmp",
    "SPOOKY_SCROLL",  # <-- Identifier for your new scrolling message
)

EVENT_DAY_IMAGE = "bmps/happy_halloween.bmp"
SYNCHRONIZE_CLOCK = True

# --- Display setup ---
matrixportal = MatrixPortal(status_neopixel=board.NEOPIXEL, debug=True)

# Set the brightness (0.0 to 1.0)
matrixportal.brightness = 0.3

# --- Add the static text label for the countdown (index 0) ---
matrixportal.add_text(
    text_font="fonts/Arial-12.bdf",
    text_position=(4, 10),
    text_color=0xEF7F31,  # Orange
)

# --- Add the scrolling text label for the custom message (index 1) ---
matrixportal.add_text(
    text_font="fonts/Arial-12.bdf",
    text_position=(0, 10), # Y-position for the scroll
    scrolling=True,
    text_color=0x800080 # Purple
)

current_frame = -1 # Start at -1 to ensure first frame is 0

def set_time_until(unit=None):
    """Calculates and displays the time remaining."""
    matrixportal.set_text("", 1) # Clear scrolling text (index 1)

    event_time = time.struct_time(
        (EVENT_YEAR, EVENT_MONTH, EVENT_DAY, EVENT_HOUR, EVENT_MINUTE, 0, -1, -1, False)
    )
    now = time.localtime()
    remaining = time.mktime(event_time) - time.mktime(now)

    if remaining <= 0:
        matrixportal.set_background(EVENT_DAY_IMAGE)
        matrixportal.set_text("", 0)
        return

    remaining //= 60
    mins_remaining = remaining % 60
    remaining //= 60
    hours_remaining = remaining % 24
    days_remaining = remaining // 24

    text = ""
    if unit == "DAYS":
        text = f"{days_remaining} day{'s' if days_remaining != 1 else ''}"
    elif unit == "HOURS":
        text = f"{hours_remaining} hour{'s' if hours_remaining != 1 else ''}"
    elif unit == "MINUTES":
        text = f"{mins_remaining} min{'s' if mins_remaining != 1 else ''}"

    matrixportal.set_text(text, 0)
    matrixportal.set_background(0)

def set_next_frame():
    """Sets up the content for the next frame in the sequence."""
    global current_frame
    current_frame = (current_frame + 1) % len(FRAMES)

    frame_content = FRAMES[current_frame]
    print(frame_content)

    if frame_content.endswith(".bmp"):
        matrixportal.set_background(frame_content)
        matrixportal.set_text("", 0)
        matrixportal.set_text("", 1)
    elif frame_content == "SPOOKY_SCROLL":
        matrixportal.set_background(0)
        matrixportal.set_text("", 0)
        matrixportal.set_text("Spooky Gittins Haus", 1)
    else:
        set_time_until(frame_content)

# --- Main Loop ---
if SYNCHRONIZE_CLOCK:
    try:
        matrixportal.get_local_time()
    except (ValueError, RuntimeError) as e:
        print("Failed to get time, will retry in 10 seconds. Error:", e)
        time.sleep(10)
        matrixportal.get_local_time() # Retry once

# Set initial frame
set_next_frame()
last_frame_change = time.monotonic()

while True:
    frame_type = FRAMES[current_frame]

    # --- THIS IS THE MAIN LOGIC CHANGE ---
    if frame_type == "SPOOKY_SCROLL":
        # If it's the scrolling frame, continuously scroll
        matrixportal.scroll()
        time.sleep(SCROLL_SPEED)

        # Check if the scroll duration has passed
        if time.monotonic() - last_frame_change > (FRAME_DURATION * 2): # Let it scroll for longer
            set_next_frame()
            last_frame_change = time.monotonic()
    else:
        # If it's a static frame, just wait
        time.sleep(FRAME_DURATION)
        set_next_frame()
        last_frame_change = time.monotonic()
