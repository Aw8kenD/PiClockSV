"""Ask the root-owned bedside-poweroff helper to halt the Pi."""

from __future__ import annotations

import logging
import subprocess
from pathlib import Path

log = logging.getLogger(__name__)

HELPER = "/usr/local/sbin/bedside-poweroff"


def request_poweroff(helper: str = HELPER) -> tuple[bool, str]:
    """Run the shutdown helper. True means poweroff was accepted."""
    if not Path(helper).is_file():
        return False, f"missing helper {helper} — run install.sh"

    try:
        result = subprocess.run(
            ["sudo", "-n", helper],
            capture_output=True,
            text=True,
            timeout=30,
            check=False,
        )
    except (OSError, subprocess.SubprocessError) as exc:
        log.warning("Shutdown failed: %s", exc)
        return False, str(exc)

    if result.returncode != 0:
        msg = (result.stderr or result.stdout or "bedside-poweroff failed").strip()
        lines = msg.splitlines()
        err = lines[-1] if lines else "bedside-poweroff failed"
        log.warning("Shutdown failed: %s", err)
        return False, err

    log.info("Shutdown requested")
    return True, ""
