# Display WMATA Metrorail times on a dot-matrix display
# Copyright (C) 2020  Kenneth Schneider

# This program is free software; you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation; either version 2 of the License, or
# (at your option) any later version.

# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.

# You should have received a copy of the GNU General Public License along
# with this program; if not, write to the Free Software Foundation, Inc.,
# 51 Franklin Street, Fifth Floor, Boston, MA 02110-1301 USA.
from rgbmatrix import graphics
import os
import time

ROW_HEIGHT = 11 # 10 lit pixels and a dark line
WIDTH = 128
SLIDE_DELAY = 0.05
SCROLL_DELAY = 0.02

# Color values are chosen to stay distinct at pwm_bits = 3
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GREEN = (0, 230, 0)
BACKGROUND = (0, 0, 115) # Dimmest blue that lights up
ALERT_BAR = (200, 200, 200) # Below full white to limit glare and power draw

# (badge color, badge text color)
BADGE_COLORS = {
    "RD": ((255, 0, 0), WHITE),
    "OR": ((255, 150, 0), BLACK),
    "YL": ((255, 215, 0), BLACK),
    "GR": ((0, 180, 60), WHITE),
    "BL": ((0, 150, 220), WHITE),
    "SV": ((165, 165, 165), BLACK),
}
UNKNOWN_BADGE_COLORS = (WHITE, BLACK)


def has_departed(previous_trains, trains):
    """Trains are (line, car, destination, minutes), soonest first."""
    if not previous_trains or not trains:
        return False

    stages = ("ARR", "BRD")
    old_line, _, old_dest, old_time = previous_trains[0]
    line, _, dest, time_left = trains[0]
    if old_time not in stages:
        return False
    if (line, dest) != (old_line, old_dest) or time_left not in stages:
        return True
    return stages.index(time_left) < stages.index(old_time)


class ModernDisplay:
    def __init__(self, matrix, font_file):
        self.matrix = matrix
        # Frame canvases are never freed, so reuse this one
        self.canvas = matrix.CreateFrameCanvas()
        self.font = graphics.Font()
        self.font.LoadFont(font_file)
        self.small_font = graphics.Font()
        self.small_font.LoadFont(os.path.join(os.path.dirname(font_file), "4x6.bdf"))

    def show_trains(self, trains):
        self._show(self._train_rows(trains))

    def slide_out_departed(self, departed_train, trains, alert_follows):
        """Slide the departed train off the top while the next row comes in from the bottom."""
        rows = self._train_rows(trains)
        if alert_follows:
            rows[2] = self._alert_row()
        # Keep the old numbers until the rows have settled
        moving = [self._train_row(1, departed_train)]
        moving += [self._train_row(i + 2, train) for i, train in enumerate(trains[:2])]
        moving += [self._blank_row] * (3 - len(moving)) + [rows[2]]
        for offset in range(ROW_HEIGHT):
            self._show(moving, offset=offset)
            time.sleep(SLIDE_DELAY)
        self._show(rows)

    def raise_alert_bar(self, trains):
        rows = self._train_rows(trains)
        self._swap_bottom_row(rows[:2], rows[2], self._alert_row())

    def lower_alert_bar(self, trains):
        rows = self._train_rows(trains)
        self._swap_bottom_row(rows[:2], self._alert_row(), rows[2])

    def scroll_alert(self, trains, message):
        rows = self._train_rows(trains)
        text_width = len(message) * 6
        for x in range(WIDTH, 13 - text_width, -1):
            rows[2] = self._alert_row(message, x)
            self._show(rows)
            time.sleep(SCROLL_DELAY)

    def _swap_bottom_row(self, top_rows, old_row, new_row):
        for row, drops in ((old_row, range(ROW_HEIGHT)), (new_row, range(ROW_HEIGHT, -1, -1))):
            for drop in drops:
                self._show(top_rows + [row], bottom_drop=drop)
                time.sleep(SLIDE_DELAY)

    def _show(self, rows, offset=0, bottom_drop=0):
        self.canvas.Clear()
        for i, draw_row in enumerate(rows):
            top = i * ROW_HEIGHT - offset
            if i == len(rows) - 1:
                top += bottom_drop
            draw_row(top)
        self.canvas = self.matrix.SwapOnVSync(self.canvas)

    def _train_rows(self, trains):
        rows = [self._train_row(i + 1, train) for i, train in enumerate(trains[:3])]
        return rows + [self._blank_row] * (3 - len(rows))

    def _train_row(self, number, train):
        return lambda top: self._draw_train(top, number, *train)

    def _alert_row(self, message="", x=WIDTH):
        return lambda top: self._draw_alert(top, message, x)

    def _blank_row(self, top):
        self._fill(0, top, WIDTH, BACKGROUND)

    def _fill(self, x, top, width, color):
        for y in range(top, top + ROW_HEIGHT - 1):
            self._line(x, x + width - 1, y, color)

    def _line(self, x0, x1, y, color):
        graphics.DrawLine(self.canvas, x0, y, x1, y, graphics.Color(*color))

    def _text(self, x, baseline, color, text, font=None):
        graphics.DrawText(self.canvas, font or self.font, x, baseline, graphics.Color(*color), text)

    def _draw_badge(self, x, top, color, text_color, letter):
        for y, inset in enumerate((3, 1, 1, 0, 0, 0, 0, 1, 1, 3)):
            self._line(x + inset, x + 10 - inset, top + y, color)
        self._text(x + 3, top + 8, text_color, letter)

    def _draw_train(self, top, number, line, car, dest, minutes):
        baseline = top + 8

        self._blank_row(top)
        self._text(0, baseline, WHITE, str(number))
        self._line(6, 6, baseline - 1, WHITE)

        if line != "No": # No Passenger trains have no line
            letter = line[0] if line in BADGE_COLORS else "?"
            self._draw_badge(8, top, *BADGE_COLORS.get(line, UNKNOWN_BADGE_COLORS), letter)

        self._text(21, baseline, GREEN if car == "8" else WHITE, car or "-")
        self._text(28, baseline, WHITE, dest)

        if minutes.isdigit():
            self._text(115 - len(minutes)*6, baseline, WHITE, minutes)
            self._text(117, baseline, WHITE, "min", self.small_font)
        else: # ARR, BRD
            self._text(129 - len(minutes)*6, baseline, WHITE, minutes)

    def _draw_alert(self, top, message, x):
        self._fill(0, top, WIDTH, ALERT_BAR)
        self._text(x, top + 8, BLACK, message)
        self._fill(0, top, 14, ALERT_BAR) # Hide text that has passed under the icon
        self._draw_badge(2, top, BLACK, ALERT_BAR, "!")
