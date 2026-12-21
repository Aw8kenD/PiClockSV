"""Shutdown helper and corner wiring (does not power off the machine)."""

from __future__ import annotations

import os
import stat
import subprocess
import tempfile
import unittest
from pathlib import Path

from bedside_clock.gesture import corner_rect
from bedside_clock.poweroff import request_poweroff

ROOT = Path(__file__).resolve().parent.parent
HELPER = ROOT / "scripts" / "bedside-poweroff"


class PoweroffHelperTests(unittest.TestCase):
    def test_helper_is_executable_script(self) -> None:
        self.assertTrue(HELPER.is_file())
        mode = HELPER.stat().st_mode
        self.assertTrue(mode & stat.S_IXUSR)
        text = HELPER.read_text(encoding="utf-8")
        self.assertIn("systemctl poweroff", text)
        self.assertNotIn("reboot", text)

    def test_rejects_arguments(self) -> None:
        result = subprocess.run(
            [str(HELPER), "now"],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(result.returncode, 2)
        self.assertIn("usage: bedside-poweroff", result.stderr)

    def test_calls_systemctl_poweroff(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            stub = Path(tmp) / "systemctl"
            log = Path(tmp) / "systemctl.log"
            stub.write_text(
                "#!/bin/sh\n"
                f"printf '%s\\n' \"$*\" > '{log}'\n"
                "exit 0\n",
                encoding="utf-8",
            )
            stub.chmod(0o755)
            env = os.environ.copy()
            env["PATH"] = tmp + os.pathsep + env.get("PATH", "")
            result = subprocess.run(
                [str(HELPER)],
                capture_output=True,
                text=True,
                env=env,
                check=False,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(log.read_text(encoding="utf-8").strip(), "poweroff")

    def test_missing_helper(self) -> None:
        ok, err = request_poweroff("/no/such/bedside-poweroff")
        self.assertFalse(ok)
        self.assertIn("missing helper", err)

    def test_top_right_corner(self) -> None:
        self.assertEqual(corner_rect("top_right", 90, 480, 320), (390, 0, 480, 90))


if __name__ == "__main__":
    unittest.main()
