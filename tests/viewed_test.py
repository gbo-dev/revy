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

with tempfile.TemporaryDirectory() as directory:
    home = Path(directory)
    root = home / "repo"
    root.mkdir()
    env = dict(os.environ, XDG_CONFIG_HOME=str(home / "config"), XDG_STATE_HOME=str(home / "state"), TERM="xterm-256color")
    file = root / "example.txt"
    file.write_text("BASELINE\nkeep\nold\n")
    for args in [["init", "-q"], ["add", "."], ["-c", "user.name=Test", "-c", "user.email=test@example.com",
            "commit", "-qm", "base"]]:
        subprocess.run(["git", *args], cwd=root, env=env, check=True)
    file.write_text("FIRST_ROUND\nkeep\nold\n")
    master, slave = pty.openpty()
    fcntl.ioctl(slave, termios.TIOCSWINSZ, struct.pack("HHHH", 24, 120, 0, 0))
    proc = subprocess.Popen([EXE], cwd=root, stdin=slave, stdout=slave, stderr=slave, env=env)
    try:
        read_until(master, b"q quit")
        os.write(master, b"d")
        read_until(master, b"No viewed snapshot")
        os.write(master, b"v")
        read_until(master, b"Viewed")
        os.write(master, b"u")
        read_until(master, b"Undid review mark")
        os.write(master, b"d")
        read_until(master, b"No viewed snapshot")
        os.write(master, b"v")
        read_until(master, b"Viewed")
        file.write_text("SECOND_ROUND\nkeep\nnew\n")
        os.write(master, b"r")
        read_until(master, b"1 changed")
        os.write(master, b"d")
        frame = read_until(master, b"d all changes", strip_styles=True)
        assert b"FIRST_ROUND" in frame and b"BASELINE" not in frame, frame
        os.write(master, b"d")
        read_until(master, b"BASELINE", strip_styles=True)
        file.write_text("STALE\n")
        os.write(master, b"d")
        read_until(master, b"File changed")
        os.write(master, b"rd")
        read_until(master, b"d all changes")
        os.write(master, b"v")
        read_until(master, "✓".encode())
        os.write(master, b"q")
        assert proc.wait(timeout=3) == 0
    finally:
        if proc.poll() is None:
            proc.kill()
            proc.wait()
        os.close(master)
        os.close(slave)
    review(root, env, b"Viewed")
    print("Since viewed, stale file recovery and full patch identity passed")

with tempfile.TemporaryDirectory() as directory:
    home = Path(directory)
    root = home / "repo"
    root.mkdir()
    env = dict(os.environ, XDG_CONFIG_HOME=str(home / "config"), XDG_STATE_HOME=str(home / "state"), TERM="xterm-256color")
    files = [root / f"{name}.txt" for name in "abc"]
    for file in files:
        file.write_text(f"BASE_{file.stem}\n")
    for args in [["init", "-q"], ["add", "."], ["-c", "user.name=Test", "-c", "user.email=test@example.com",
            "commit", "-qm", "base"]]:
        subprocess.run(["git", *args], cwd=root, env=env, check=True)
    for file in files:
        file.write_text("FIRST_ALPHA\n" if file.stem == "a" else f"ONE_{file.stem}\n")
    master, slave = pty.openpty()
    fcntl.ioctl(slave, termios.TIOCSWINSZ, struct.pack("HHHH", 24, 120, 0, 0))
    proc = subprocess.Popen([EXE], cwd=root, stdin=slave, stdout=slave, stderr=slave, env=env)
    try:
        read_until(master, b"q quit")
        os.write(master, b"   ")
        read_until(master, b"All files viewed")
        for file in (files[0], files[2]):
            file.write_text(f"TWO_{file.stem}\n")
        (root / "d.txt").write_text("BRAND_NEW\n")
        os.write(master, b"r")
        read_until(master, b"1/4 viewed  2 changed")
        os.write(master, b"d")
        frame = read_until(master, b"d all changes", strip_styles=True)
        assert b"ROUND" in frame and b"ONE_c" in frame, frame
        os.write(master, b"\x0b")
        read_until(master, b"FIRST_ALPHA", strip_styles=True)
        os.write(master, b"1j")
        read_until(master, b"ONE_c", strip_styles=True)
        os.write(master, b"2/FIRST_ALPHA\r")
        read_until(master, b"FIRST_ALPHA", strip_styles=True)
        os.write(master, b"\x1b")
        read_until(master, b"d all changes")
        os.write(master, b"  ")
        read_until(master, b"BRAND_NEW")
        os.write(master, b"d")
        read_until(master, b"ALL")
        os.write(master, b"q")
        assert proc.wait(timeout=3) == 0
    finally:
        if proc.poll() is None:
            proc.kill()
            proc.wait()
        os.close(master)
        os.close(slave)
    print("Round mode spans files, skips reviewed paths and shows new additions")

with tempfile.TemporaryDirectory() as directory:
    home = Path(directory)
    root = home / "repo"
    root.mkdir()
    env = dict(os.environ, XDG_CONFIG_HOME=str(home / "config"), XDG_STATE_HOME=str(home / "state"), TERM="xterm-256color")
    source = root / "alpha"
    source.write_text("before\n" + "same\n" * 20 + "end\n")
    for args in [["init", "-q"], ["add", "."], ["-c", "user.name=Test", "-c", "user.email=test@example.com",
            "commit", "-qm", "base"]]:
        subprocess.run(["git", *args], cwd=root, env=env, check=True)
    source.write_text("after\n" + "same\n" * 20 + "new\n")
    (root / "beta").write_text("BETA_SOURCE\n")
    master, slave = pty.openpty()
    fcntl.ioctl(slave, termios.TIOCSWINSZ, struct.pack("HHHH", 24, 120, 0, 0))
    proc = subprocess.Popen([EXE], cwd=root, stdin=slave, stdout=slave, stderr=slave, env=env)
    try:
        read_until(master, b"q quit")
        os.write(master, b"m")
        read_until(master, b"Partial")
        record = next((home / "state").glob("revy/viewed/*/*"))
        partial = record.read_bytes()
        assert partial.endswith(b"\n10")
        os.write(master, b" ")
        read_until(master, b"BETA_SOURCE")
        os.write(master, b"u")
        read_until(master, b"Undid review mark")
        assert record.read_bytes() == partial
        os.write(master, b"U")
        read_until(master, b"Unified")
        os.write(master, b"u")
        read_until(master, b"Undid review mark")
        assert not record.exists()
        os.write(master, b"u")
        read_until(master, b"No review marks")
        os.write(master, b"v")
        read_until(master, b"Viewed")
        record.write_text("another session")
        os.write(master, b"u")
        read_until(master, b"Saved mark changed")
        assert record.read_text() == "another session"
        os.write(master, b"q")
        assert proc.wait(timeout=3) == 0
    finally:
        if proc.poll() is None:
            proc.kill()
            proc.wait()
        os.close(master)
        os.close(slave)
    print("Cross-file undo, partial progress, unified view and concurrent mark protection passed")
