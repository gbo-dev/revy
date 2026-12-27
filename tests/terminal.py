"""Shared pseudo-terminal helpers for the release binary."""

import os
from pathlib import Path
import re
import select
import time

EXE = Path(__file__).resolve().parents[1] / "revy"


def read_until(fd, token, *, strip_styles=False):
    deadline = time.monotonic() + 3
    data = bytearray()
    while token not in data:
        remaining = max(0, deadline - time.monotonic())
        if not select.select([fd], [], [], remaining)[0]:
            raise RuntimeError(f"Missing {token!r}, last output {data[-160:]!r}")
        data.extend(os.read(fd, 65536))
        if strip_styles:
            # Inline color and underline changes can split a visible word.
            data[:] = re.sub(rb"\x1b\[[0-9;]*m", b"", data)
    return data
