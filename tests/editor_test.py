"""Exercise the actual terminal handoff with a disposable editor and repository."""

import fcntl
import os
from pathlib import Path
import pty
import struct
import subprocess
import tempfile
import termios

from terminal import EXE, read_until


def run(root, editor, warning=None):
    master, slave = pty.openpty()
    fcntl.ioctl(slave, termios.TIOCSWINSZ, struct.pack("HHHH", 24, 120, 0, 0))
    env = dict(os.environ, XDG_CONFIG_HOME=str(root / ".git" / "test-config"), TERM="xterm-256color", REVY_EDITOR=editor,
               VISUAL="unused", EDITOR="unused", PATH=f"{root.parent}:{os.environ['PATH']}")
    proc = subprocess.Popen([EXE], cwd=root, stdin=slave, stdout=slave, stderr=slave, env=env)
    try:
        read_until(master, b"q quit")
        os.write(master, b"e" if warning else b"Uw/changed\re")
        if warning:
            read_until(master, warning)
        else:
            read_until(master, b"SAVED")
            os.write(master, b"e")
            read_until(master, b"No changes")
            assert proc.wait(timeout=3) == 0
            return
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
    target = root / "-file with spaces.txt"
    target.write_text("first\noriginal\n")
    for args in [["init", "-q"], ["add", "."], ["-c", "user.name=Test",
            "-c", "user.email=test@example.com", "commit", "-qm", "base"]]:
        subprocess.run(["git", *args], cwd=root, check=True)
    target.write_text("first\n" + "x" * 3000 + "changed\n")
    editor = root.parent / "test-editor"
    editor.write_text("""#!/bin/sh
set -eu
test -t 0 && test -t 1 && test -t 2 || exit 1
test "$1" = +2
test "$2" = './-file with spaces.txt'
if grep -q SAVED "$2"; then
    git restore -- "$2"
else
    printf 'first\\nSAVED\\n' > "$2"
fi
""")
    editor.chmod(0o700)
    run(root, "missing-test-editor", b"Cannot launch editor")
    run(root, editor.name)
    target.unlink()
    run(root, editor.name, b"File unavailable")
    target.symlink_to(editor)
    run(root, editor.name, b"Cannot edit through a symlink")
    print("Editor round trip passed")
