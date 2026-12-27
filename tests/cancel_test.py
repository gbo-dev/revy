"""Exercise actual process-group cancellation without relying on repository size."""

import os
from pathlib import Path
import pty
import fcntl
import shutil
import struct
import subprocess
import tempfile
import termios
import time

from terminal import EXE, read_until


def gone(pid):
    end = time.monotonic() + 2
    while time.monotonic() < end:
        try:
            os.kill(pid, 0)
        except ProcessLookupError:
            return
        time.sleep(0.01)
    raise AssertionError(f"Git helper {pid} survived cancellation")


with tempfile.TemporaryDirectory() as directory:
    home = Path(directory)
    root = home / "repo"
    root.mkdir()
    for args in [["init", "-q"], ["-c", "user.name=Test", "-c", "user.email=test@example.com",
                                "commit", "--allow-empty", "-qm", "base"]]:
        subprocess.run(["git", *args], cwd=root, check=True)
    (root / "a.txt").write_text("FIRST_SOURCE\n")
    (root / "b.txt").write_text("OTHER_TARGET\n")
    gate = home / "block"
    ids = home / "pids"
    wrapper = home / "git"
    wrapper.write_text("""#!/bin/sh
if test -s "$GATE"; then exit 2; fi
if test -f "$GATE"; then
    sleep 12 &
    echo "$$ $!" >> "$IDS"
    wait
fi
exec "$REAL_GIT" "$@"
""")
    wrapper.chmod(0o700)
    env = dict(os.environ, XDG_CONFIG_HOME=str(root / ".git" / "test-config"), PATH=f"{home}:{os.environ['PATH']}", REAL_GIT=shutil.which("git"),
               GATE=str(gate), IDS=str(ids), TERM="xterm-256color", XDG_STATE_HOME=str(home / "state"))
    master, slave = pty.openpty()
    fcntl.ioctl(slave, termios.TIOCSWINSZ, struct.pack("HHHH", 24, 120, 0, 0))
    proc = subprocess.Popen([EXE], cwd=root, env=env, stdin=slave, stdout=slave, stderr=slave)
    try:
        read_until(master, b"FIRST_SOURCE")
        for keys in [b"a", b"\r", b"r", b"\x0c", b"fb.txt\r", b"/TARGET\r"]:
            ids.write_text("")
            gate.touch()
            os.write(master, keys)
            read_until(master, b"Reading Git")
            os.write(master, b"\x1b")
            read_until(master, b"Git cancelled")
            leaders = ids.read_text().splitlines()
            assert len(leaders) == (2 if keys == b"r" else 1), leaders
            for pair in leaders:
                for pid in pair.split():
                    gone(int(pid))
            gate.unlink()
            os.write(master, b"f")
            read_until(master, b"Enter open")
            os.write(master, b"\x1b")
            read_until(master, b"FIRST_SOURCE")
        gate.write_text("fail")
        os.write(master, b"s")
        read_until(master, b"Enter files")
        os.write(master, b"\rj\r")
        read_until(master, b"Git failed")
        os.write(master, b"s")
        read_until(master, b"Enter files")
        os.write(master, b"s")
        read_until(master, b"FIRST_SOURCE")
        os.write(master, b"\x0c")
        read_until(master, b"Git failed")
        gate.unlink()
        os.write(master, b"\x0c")
        read_until(master, b"OTHER_")
        gate.touch()
        os.write(master, b"r")
        read_until(master, b"Reading Git")
        os.write(master, b"q")
        assert proc.wait(timeout=2) == 0
        # Both discovery processes are blocked before the first useful frame.
        ids.write_text("")
        proc = subprocess.Popen([EXE], cwd=root, env=env, stdin=slave, stdout=slave, stderr=slave)
        read_until(master, b"Reading Git")
        os.write(master, b"\x1b")
        assert proc.wait(timeout=2) == 0
        for pid in ids.read_text().split():
            gone(int(pid))
    finally:
        if proc.poll() is None:
            proc.kill()
            proc.wait()
        os.close(master)
        os.close(slave)
    print("Git cancellation and recovery passed")
