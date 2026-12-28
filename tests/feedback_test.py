"""Exercise local review feedback through a terminal and a clean stdout pipe."""

import base64
import fcntl
import os
from pathlib import Path
import pty
import struct
import subprocess
import tempfile
import termios

from terminal import EXE, read_until


with tempfile.TemporaryDirectory() as directory:
    root = Path(directory) / "repo"
    root.mkdir()
    env = dict(os.environ, XDG_STATE_HOME=str(root.parent / "state"),
               XDG_CONFIG_HOME=str(root.parent / "config"), TERM="xterm-256color")

    def git(*args):
        subprocess.run(["git", "-c", "user.name=Test", "-c", "user.email=test@example.com",
                        *args], cwd=root, env=env, check=True)

    def export(*args):
        return subprocess.run([EXE, "feedback", *args], cwd=root, env=env, timeout=5,
                              stdin=subprocess.DEVNULL, capture_output=True, check=True)

    git("init", "-q")
    first = root / "alpha.txt"
    last = root / "beta.txt"
    first.write_text("before\n" + "middle\n" * 20 + "tail\n")
    last.write_text("old\n")
    git("add", ".")
    git("commit", "-qm", "base")
    first.write_text("after\n" + "middle\n" * 20 + "end\n")
    last.write_text("new\n")
    assert export().stdout == b""
    master, slave = pty.openpty()
    fcntl.ioctl(slave, termios.TIOCSWINSZ, struct.pack("HHHH", 24, 120, 0, 0))
    proc = subprocess.Popen([EXE], cwd=root, env=env, stdin=slave, stdout=slave, stderr=slave)

    def send(keys, token):
        os.write(master, keys)
        return read_until(master, token, strip_styles=True)

    try:
        assert b"Hunk 1/2" in read_until(master, b"q quit", strip_styles=True)
        send(b"Vhi", b"Note old 1")
        send(b"Keep this check\r", b"Note saved locally")
        send(b"Vli", b"Note new 1")
        send(b"Explain this change\r", b"Note saved locally")
        send(b"I", b"Enter jump")
        send(b"i", b"Note old 1")
        send(b"\x1b", b"q quit")
        send(b"m", b"Partial")
        send(b"a", b"Full")
        send(b"i\x1b[A", b"Note new 18")
        send(b"Check context\x1b[B\r", b"Note saved locally")
        send(b"\x0a", b"beta.txt")
        send(b"iUse a guard\r", b"Note saved locally")
        frame = send(b"b", b"print & quit")
        assert b"4/4 selected" in frame and b"Check context" in frame, frame
        result = export()
        assert not result.stderr and result.stdout == (
            b"alpha.txt\n  old 1: Keep this check\n  new 1: Explain this change\n"
            b"  new 18: Check context\n\nbeta.txt\n  new 1: Use a guard\n"), result
        selected = result.stdout.replace(b"  old 1: Keep this check\n", b"")
        send(b" y", base64.b64encode(selected))
        last.write_text("different\n")
        send(b"p", b"Patch changed")
        stale = export()
        assert b"beta.txt" in stale.stderr and b"Use a guard" not in stale.stdout
        last.write_text("new\n")
        printed = send(b"p", b"Use a guard\r\n")
        assert printed.replace(b"\r\n", b"\n").endswith(selected), printed
        assert proc.wait(timeout=3) == 0
    finally:
        if proc.poll() is None:
            proc.kill()
            proc.wait()
        os.close(master)
        os.close(slave)
    git("add", ".")
    git("commit", "-qm", "reviewed")
    assert export("show", "HEAD").stdout == result.stdout
    # Invalid or oversized local state must not leak a partial message to a pipe.
    record = next((root.parent / "state").glob("revy/viewed/*/notes/*"))
    for data in (b"malformed", b"0,1\t" + b"x" * 65536):
        record.write_bytes(data)
        failed = subprocess.run([EXE, "feedback", "show", "HEAD"], cwd=root, env=env,
                                capture_output=True, timeout=5)
        assert failed.returncode and not failed.stdout and failed.stderr
    print("Feedback coordinates, clipboard, stdout, history and stale versions passed")
