"""Backlight sysfs writes, including a full blank (no hardware required)."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from bedside_clock.backlight import Backlight


class BacklightBlankTests(unittest.TestCase):
    def test_level_zero_blanks_brightness_and_power(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            brightness = root / "brightness"
            power = root / "bl_power"
            brightness.write_text("1\n", encoding="ascii")
            power.write_text("0\n", encoding="ascii")
            backlight = Backlight(mode="sysfs", sysfs_path=str(brightness), max_value=1)
            backlight.set_level(0)
            self.assertEqual(brightness.read_text(encoding="ascii").strip(), "0")
            self.assertEqual(power.read_text(encoding="ascii").strip(), "4")

    def test_level_on_unblanks(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            brightness = root / "brightness"
            power = root / "bl_power"
            brightness.write_text("0\n", encoding="ascii")
            power.write_text("4\n", encoding="ascii")
            backlight = Backlight(mode="sysfs", sysfs_path=str(brightness), max_value=1)
            backlight.set_level(100)
            self.assertEqual(power.read_text(encoding="ascii").strip(), "0")
            self.assertEqual(brightness.read_text(encoding="ascii").strip(), "1")


if __name__ == "__main__":
    unittest.main()
