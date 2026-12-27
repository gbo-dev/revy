"""Verify progress across separate processes without touching user state."""

import fcntl
import os
from pathlib import Path
import pty
import struct
import subprocess
import tempfile
import termios

from terminal import EXE, read_until


def review(root, env, initial, toggle=None):
    master, slave = pty.openpty()
    fcntl.ioctl(slave, termios.TIOCSWINSZ, struct.pack("HHHH", 24, 120, 0, 0))
    proc = subprocess.Popen([EXE], cwd=root, stdin=slave, stdout=slave, stderr=slave, env=env)
    try:
        frame = read_until(master, b"q quit")
        assert initial in frame and "╱".encode() not in frame, frame
        if toggle:
            os.write(master, b"v")
            read_until(master, toggle)
        os.write(master, b"q")
        assert proc.wait(timeout=3) == 0
    finally:
        if proc.poll() is None:
            proc.kill()
            proc.wait()
        os.close(master)
        os.close(slave)


with tempfile.TemporaryDirectory() as directory:
    home = Path(directory)
    root = home / "repo"
    root.mkdir()
    env = dict(os.environ, XDG_CONFIG_HOME=str(root / ".git" / "test-config"), HOME=directory, XDG_STATE_HOME=str(home / "state"), TERM="xterm-256color")
    for args in [["init", "-q"], ["-c", "user.name=Test", "-c", "user.email=test@example.com",
            "commit", "--allow-empty", "-qm", "base"]]:
        subprocess.run(["git", *args], cwd=root, env=env, check=True)
    file = root / "example.go"
    file.write_text("package first\n")
    review(root, env, b"Unread", "✓".encode())
    review(root, env, b"Viewed")
    file.write_text("package other\n")
    review(root, env, b"Changed", "✓".encode())
    review(root, env, b"Viewed", b"Unre")  # The final d is unchanged in the terminal grid.
    review(root, env, b"Unread")
    env["XDG_STATE_HOME"] = "relative"
    review(root, env, b"Unread", "✓".encode())
    assert (home / ".local/state/revy/viewed").is_dir()
    assert not (root / "relative").exists()
    env["XDG_STATE_HOME"] = str(file)
    review(root, env, b"Unread", b"Cannot save")
    print("Viewed state round trip passed")
