"""Check Git comparisons and live changes against a real temporary working tree."""

from contextlib import contextmanager
import fcntl
import os
from pathlib import Path
import pty
import struct
import subprocess
import tempfile
import termios

from perf import EXE, read_until


@contextmanager
def viewer(root, *args):
    master, slave = pty.openpty()
    fcntl.ioctl(slave, termios.TIOCSWINSZ, struct.pack("HHHH", 24, 120, 0, 0))
    env = dict(os.environ, TERM="xterm-256color", XDG_STATE_HOME=str(root.parent / "state"))
    proc = subprocess.Popen([EXE, *args], cwd=root, env=env, stdin=slave, stdout=slave, stderr=slave)
    try:
        yield master
        os.write(master, b"q")
        assert proc.wait(timeout=3) == 0
    finally:
        if proc.poll() is None:
            proc.kill()
            proc.wait()
        os.close(master)
        os.close(slave)


with tempfile.TemporaryDirectory() as directory:
    root = Path(directory) / "repo"
    root.mkdir()

    def git(*args):
        subprocess.run(["git", "-c", "user.name=Test", "-c", "user.email=test@example.com",
                        *args], cwd=root, check=True)

    git("init", "-q")
    file = root / "story.txt"
    for text in ["ORIGINAL", "COMMITTED"]:
        file.write_text(text + "\n")
        git("add", ".")
        git("commit", "-qm", text)
    file.write_text("WORKTREE\n")
    for args, base, head in [(("@",), b"COMMITTED", b"WORKTREE"),
                             (("@~1",), b"ORIGINAL", b"WORKTREE"),
                             (("@~1..@",), b"ORIGINAL", b"COMMITTED"),
                             (("@~1...@",), b"ORIGINAL", b"COMMITTED"),
                             (("show",), b"ORIGINAL", b"COMMITTED")]:
        with viewer(root, *args) as fd:
            frame = read_until(fd, b"q quit")
            assert base in frame and head in frame, (args, frame)
    with viewer(root) as fd:
        read_until(fd, b"q quit")
        file.write_text("MANUAL\n")
        os.write(fd, b"r")
        read_until(fd, b"MANUAL")
    file.write_text("COMMITTED\n")
    with viewer(root, "--watch") as fd:
        read_until(fd, b"No changes")
        file.write_text("INITIAL\n")
        read_until(fd, b"INITIAL")
        temp = root / "save.tmp"
        temp.write_text("REPLACED\n")
        temp.replace(file)
        read_until(fd, b"REPLACED")
        file.write_text("COMMITTED\n")
        read_until(fd, b"No changes")
        (root / "added.txt").write_text("UNTRACKED\n")
        read_until(fd, b"UNTRACKED")
    file.write_text("FIRST_SOURCE\n")
    (root / "ahelper").mkdir()
    (root / "ahelper" / "data.txt").write_text("PATH_ONLY\n")
    (root / "helper.txt").write_text("MIDDLE_SOURCE\n")
    (root / "story_notes.txt").write_text("LAST_SOURCE\nCOMMITTED\n")
    with viewer(root) as fd:
        read_until(fd, b"q quit")
        # The first match is on the deleted side. Skip non-matching files in both directions.
        os.write(fd, b"/COMMITTED\r")
        read_until(fd, b"COMMITTED")
        os.write(fd, b"n")
        read_until(fd, b"LAST_SOURCE")
        os.write(fd, b"N")
        read_until(fd, b"FIRST_SOURCE")
        os.write(fd, b"/missing\r")
        read_until(fd, b"No matching rows")
        os.write(fd, b"\x10")
        read_until(fd, b"Enter open")
        os.write(fd, "Hå".encode())
        read_until(fd, b"No matching files")
        os.write(fd, b"\x7flp\r")
        read_until(fd, b"MIDDLE_SOURCE")
        os.write(fd, b"f")
        read_until(fd, b"Enter open")
        os.write(fd, b"\x1b")
        read_until(fd, b"MIDDLE_SOURCE")
    print("Git comparisons, live refresh, search and file selection passed")
