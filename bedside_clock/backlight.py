"""Backlight control for Waveshare / sysfs panels."""

from __future__ import annotations

import logging
import os
from pathlib import Path
from typing import Optional

log = logging.getLogger(__name__)

WAVESHARE_CANDIDATES = (
    "/sys/class/backlight/soc:backlight/brightness",
    "/sys/class/backlight/rpi_backlight/brightness",
    "/sys/class/backlight/backlight/brightness",
    "/sys/devices/platform/rpi_backlight/backlight/rpi_backlight/brightness",
    "/proc/brightness",
)


def _clamp(value: int, lo: int, hi: int) -> int:
    return max(lo, min(hi, value))


class Backlight:
    def __init__(
        self,
        mode: str = "waveshare",
        sysfs_path: str = "",
        max_value: int = 100,
    ) -> None:
        self.mode = (mode or "none").lower()
        self.max_value = max(1, int(max_value))
        self.path: Optional[Path] = None
        self._sysfs_path = ""

        if self.mode == "none":
            return

        if self.mode == "sysfs":
            self._sysfs_path = sysfs_path
            self._open_sysfs()
            return

        if self.mode == "waveshare":
            for raw in WAVESHARE_CANDIDATES:
                candidate = Path(raw)
                try:
                    if candidate.exists() and os.access(candidate, os.W_OK):
                        self.path = candidate
                        log.info("Using backlight at %s", candidate)
                        return
                except OSError:
                    continue
            log.warning(
                "No writable Waveshare backlight found; UI dimming only. "
                "Set backlight.mode to sysfs and backlight.sysfs_path if needed."
            )

    def _open_sysfs(self) -> None:
        if not self._sysfs_path:
            return
        candidate = Path(self._sysfs_path)
        if candidate.exists() and os.access(candidate, os.W_OK):
            self.path = candidate
            log.info("Using backlight at %s", candidate)
        else:
            self.path = None
            log.warning("Backlight sysfs path not writable: %s", self._sysfs_path)

    def set_level(self, percent: int) -> None:
        """Set brightness as 0–100 percent of configured max_value.

        Level 0 blanks the LCD (F) gpio backlight. Brightness alone can leave
        bl_power on, so power is cut as well.
        """
        if self.path is None and self.mode == "sysfs":
            self._open_sysfs()
        if self.path is None:
            if percent <= 0:
                log.warning("Backlight off ignored; no writable backlight path")
            return
        level = _clamp(int(round(percent / 100 * self.max_value)), 0, self.max_value)
        bl_power = self.path.parent / "bl_power"
        try:
            if level > 0:
                # Unblank gpio-backlight power when raising level (LCD F).
                if bl_power.exists():
                    try:
                        bl_power.write_text("0\n", encoding="ascii")
                    except OSError as exc:
                        log.warning("Failed to unblank backlight: %s", exc)
                self.path.write_text(f"{level}\n", encoding="ascii")
            else:
                self.path.write_text("0\n", encoding="ascii")
                # 4 = FB_BLANK_POWERDOWN. gpio-backlight can stay lit if only
                # brightness is written and bl_power remains 0.
                if bl_power.exists():
                    bl_power.write_text("4\n", encoding="ascii")
        except OSError as exc:
            log.warning("Failed to set backlight %s: %s", self.path, exc)
