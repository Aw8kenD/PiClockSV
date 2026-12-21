"""Open-area backlight hold (no display, does not touch hardware)."""

from __future__ import annotations

import unittest

from bedside_clock.gesture import OpenAreaLongPress, corner_rect


OPEN = (240, 40)  # above the center zone, between the top corners
CORNER = (20, 20)


class OpenAreaLongPressTests(unittest.TestCase):
    def setUp(self) -> None:
        self.gesture = OpenAreaLongPress(hold_seconds=1.5)
        self.gesture.set_zones(
            [
                corner_rect("top_left", 90, 480, 320),
                corner_rect("top_right", 90, 480, 320),
                corner_rect("bottom_left", 90, 480, 320),
                corner_rect("bottom_right", 90, 480, 320),
                (170, 90, 310, 230),
            ]
        )

    def test_long_press_open_area_fires(self) -> None:
        self.gesture.on_down(*OPEN, 0.0)
        self.gesture.tick(1.6)
        self.assertTrue(self.gesture.on_up(1.7))

    def test_short_tap_does_not_fire(self) -> None:
        self.gesture.on_down(*OPEN, 0.0)
        self.assertFalse(self.gesture.on_up(0.2))

    def test_press_in_a_zone_does_not_fire(self) -> None:
        self.gesture.on_down(*CORNER, 0.0)
        self.gesture.tick(1.6)
        self.assertFalse(self.gesture.on_up(1.7))

    def test_drag_cancels(self) -> None:
        self.gesture.on_down(*OPEN, 0.0)
        self.gesture.on_move(OPEN[0] + 40, OPEN[1], 0.4)
        self.gesture.tick(1.6)
        self.assertFalse(self.gesture.on_up(1.7))


if __name__ == "__main__":
    unittest.main()
