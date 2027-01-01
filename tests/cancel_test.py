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
if test -s "$GATE"; then
    case "$(cat "$GATE")" in
        empty)
            for arg do
                if test "$arg" = --full-index; then
                    echo "$$" >> "$IDS"
                    exit 0
                fi
            done
            exec "$REAL_GIT" "$@" ;;
        round)
            for arg do
                if test "$arg" = -; then
                    echo "$$" >> "$IDS"
                    exec sleep 12
                fi
            done
            exec "$REAL_GIT" "$@" ;;
        noise) head -c 4194304 /dev/zero >&2; exec "$REAL_GIT" "$@" ;;
        dense) echo "$$" >> "$IDS"; yes x | head -n 100001; exec sleep 12 ;;
        stream) echo "$$" >> "$IDS"; exec yes NOISY_HELPER >&2 ;;
        mixed) echo "$$" >> "$IDS"; while true; do printf x; echo warning >&2; done ;;
        *) exit 2 ;;
    esac
fi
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
        # A second empty patch must stop the automatic refresh.
        gate.write_text("empty")
        os.write(master, b"\x0a")
        read_until(master, b"Git returned an empty diff")
        assert len(ids.read_text().splitlines()) == 2
        os.write(master, b"v")
        read_until(master, b"Nothing to mark")
        gate.unlink()
        os.write(master, b"r")
        read_until(master, b"OTHER_TARGET")
        os.write(master, b"\x0b")
        read_until(master, b"FIRST_SOURCE")
        for keys in [b"a", b"\r", b"r", b"\x0a", b"fb.txt\r", b"/TARGET\r"]:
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
        # A new command supersedes a cross-file search. Its q is literal
        # prompt input, and v must still apply to the original file.
        ids.write_text("")
        gate.touch()
        os.write(master, b"/TARGET\r")
        read_until(master, b"Reading Git")
        os.write(master, b"/quiet")
        read_until(master, b"/quiet")
        for pid in ids.read_text().split():
            gone(int(pid))
        gate.unlink()
        os.write(master, b"\x1b")
        read_until(master, b"Esc clear")
        os.write(master, b"\x1b")
        read_until(master, b"q quit")
        os.write(master, b"v")
        read_until(master, b"Viewed  1")
        os.write(master, b"v")
        read_until(master, b"Unread  0")
        # Keep stdout open while filling stderr far beyond a pipe buffer.
        gate.write_text("noise")
        os.write(master, b"\x0a")
        read_until(master, b"OTHER_TARGET", strip_styles=True)
        os.write(master, b"\x0b")
        read_until(master, b"FIRST_SOURCE")
        for action in ("stream", "mixed"):
            ids.write_text("")
            gate.write_text(action)
            os.write(master, b"\x0a")
            read_until(master, b"Reading Git")
            os.write(master, b"\x1b")
            read_until(master, b"Git cancelled")
            gone(int(ids.read_text()))
        # Do not wait for EOF once the patch has crossed the line limit.
        ids.write_text("")
        gate.write_text("dense")
        os.write(master, b"\x0a")
        read_until(master, b"Oversized patch")
        gone(int(ids.read_text()))
        gate.unlink()
        os.write(master, b"\x0b")
        read_until(master, b"FIRST_SOURCE")
        gate.write_text("fail")
        os.write(master, b"S")
        read_until(master, b"Enter files")
        os.write(master, b"\rj\r")
        read_until(master, b"Git failed")
        os.write(master, b"S")
        read_until(master, b"Enter files")
        os.write(master, b"S")
        read_until(master, b"FIRST_SOURCE")
        os.write(master, b"\x0a")
        read_until(master, b"Git failed")
        gate.unlink()
        os.write(master, b"\x0a")
        read_until(master, b"OTHER_")
        # Aborting the second read of a round switch must preserve the
        # previous file and its since-viewed projection.
        os.write(master, b"  ")
        read_until(master, b"All files viewed")
        (root / "a.txt").write_text("REVISED_ALPHA\n")
        (root / "b.txt").write_text("REVISED_BETA\n")
        os.write(master, b"r")
        read_until(master, b"2 changed")
        os.write(master, b"d")
        read_until(master, b"d all changes")
        ids.write_text("")
        gate.write_text("round")
        os.write(master, b"\x0a")
        read_until(master, b"Reading Git")
        os.write(master, b"\x03")
        read_until(master, b"Git cancelled")
        gone(int(ids.read_text()))
        gate.unlink()
        os.write(master, b"f")
        read_until(master, b"Enter open")
        os.write(master, b"\x1b")
        held = read_until(master, b"d all changes", strip_styles=True)
        assert b"FIRST_SOURCE" in held and b"REVISED_ALPHA" in held, held
        os.write(master, b"\x0a")
        read_until(master, b"BETA", strip_styles=True)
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
