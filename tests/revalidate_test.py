"""Check repeat reviews against marks produced by individual file reads."""

from contextlib import contextmanager
import fcntl
import os
from pathlib import Path
import pty
import shutil
import struct
import subprocess
import tempfile
import termios

from terminal import EXE, read_until


@contextmanager
def viewer():
    fd, slave = pty.openpty()
    fcntl.ioctl(slave, termios.TIOCSWINSZ, struct.pack("HHHH", 36, 140, 0, 0))
    proc = subprocess.Popen([EXE], cwd=root, env=env, stdin=slave, stdout=slave, stderr=slave)
    try:
        read_until(fd, b"q quit")
        yield fd
        os.write(fd, b"q")
        read_until(fd, b"\x1b[?1049l")
        assert proc.wait(timeout=3) == 0
    finally:
        if proc.poll() is None:
            proc.kill()
            proc.wait()
        os.close(fd)
        os.close(slave)


with tempfile.TemporaryDirectory() as directory:
    home = Path(directory)
    root = home / "repo"
    root.mkdir()
    def git(*args):
        subprocess.run(["git", "-c", "user.name=Test", "-c", "user.email=test@example.com",
                        *args], cwd=root, check=True)

    git("init", "-q")
    files = [root / f"file-{i:02}" for i in range(21)]
    files += [root / "tabs\tand\nlines", root / "space [a]", root / "東京"]
    for file in files:
        file.write_text("before\n" + "context\n" * 20 + "tail\n")
    git("add", ".")
    git("commit", "-qm", "base")
    for file in files:
        file.write_text("after\n" + "context\n" * 20 + "end\n")
    files[4].write_bytes(b"binary\x00content")
    files[6].unlink()
    log = home / "batches"
    gate = home / "gate"
    wrapper = home / "git"
    wrapper.write_text("""#!/bin/sh
for arg do
    if test "$arg" = --patch; then
        echo batch >> "$LOG"
        case "$(cat "$GATE")" in
            stall) sleep 15 ;;
            huge) head -c 8500000 /dev/zero; exit 0 ;;
            large) echo ok > "$GATE"; head -c 8500000 /dev/zero; exit 0 ;;
            fail) exit 2 ;;
            race) "$REAL_GIT" "$@" || exit 2; echo edit >> file-08; exit 0 ;;
        esac
        break
    fi
done
exec "$REAL_GIT" "$@"
""")
    wrapper.chmod(0o700)
    gate.touch()
    env = dict(os.environ, XDG_STATE_HOME=str(home / "state"), TERM="xterm-256color",
               XDG_CONFIG_HOME=str(home / "config"), PATH=f"{home}:{os.environ['PATH']}",
               LOG=str(log), GATE=str(gate), REAL_GIT=shutil.which("git"))
    with viewer() as fd:
        os.write(fd, b" " * 24)
        read_until(fd, b"All files viewed")
    with viewer() as fd:
        assert not log.exists()
        os.write(fd, b"r")
        read_until(fd, b"24/24 viewed")
        assert log.read_text().splitlines() == ["batch"]
    with viewer() as fd:
        os.write(fd, b"F")
        report = read_until(fd, b"Esc close")
        assert b"24 viewed" in report and b"1 binary" in report and b"Binary  Viewed" in report, report
    for i in [3, 10, 19]:
        files[i].write_text(f"REVISED_{i}\n")
    (root / "addition").write_text("new file\n")
    with viewer() as fd:
        os.write(fd, b"F")
        report = read_until(fd, b"Esc close")
        assert b"21 viewed  3 changed  0 partial  1 unread" in report, report
        os.write(fd, b"F")
        read_until(fd, b"q quit")
        os.write(fd, b"r")
        read_until(fd, b"21/25 viewed  3 changed  0 partial  1 unread")
        os.write(fd, b"O")
        read_until(fd, b"REVISED_3")
    files[11].rename(root / "renamed")
    with viewer() as fd:
        for action, expected in [("fail", b"Git failed"), ("stall", b"Reading Git"),
                                 ("race", b"File changed during check")]:
            gate.write_text(action)
            os.write(fd, b"r")
            read_until(fd, expected)
            if action == "stall":
                os.write(fd, b"\x1b")
                read_until(fd, b"Git cancelled")
        gate.write_text("")
        os.write(fd, b"r")
        read_until(fd, b"19/26 viewed  5 changed  0 partial  2 unread")
    print("Batch verification, changed paths, concurrent edits and recovery passed")

    # More than one batch. Keep a partial mark on the second file.
    git("add", "-A")
    git("commit", "-qm", "reset fixture")
    many = [root / f"many-{i:02}" for i in range(35)]
    for file in many:
        file.write_text("before\n" + "middle\n" * 20 + "tail\n")
    git("add", ".")
    git("commit", "-qm", "multiple batches")
    for file in many:
        file.write_text("after\n" + "middle\n" * 20 + "end\n")
    with viewer() as fd:
        os.write(fd, b" " * 35)
        read_until(fd, b"All files viewed")
    with viewer() as fd:
        os.write(fd, b"\x0am")
        read_until(fd, b"All hunks viewed")
        # Clear the file explicitly, then mark only its first hunk.
        os.write(fd, b"vm")
        read_until(fd, b"Partial")
    log.write_text("")
    with viewer() as fd:
        os.write(fd, b"r")
        read_until(fd, b"34/35 viewed  0 changed  1 partial")
        assert log.read_text().splitlines() == ["batch", "batch"]
    print("Multiple batches and partial marks passed")
    gate.write_text("large")
    log.write_text("")
    with viewer() as fd:
        os.write(fd, b"r")
        read_until(fd, b"34/35 viewed  0 changed  1 partial")
        assert log.read_text().count("batch") == 4  # 32 too large, then 16 + 16 + 2.
    print("Oversized batch retry passed")


    git("add", "-A")
    git("commit", "-qm", "final check")
    many[0].write_text("only change\n")
    with viewer() as fd:
        os.write(fd, b"v")
        read_until(fd, b"Viewe")
        os.write(fd, b"F")
        assert b"All files reviewed" in read_until(fd, b"Esc close")
        for action, expected in [("fail", b"Unavailable"), ("huge", b"1 oversized")]:
            gate.write_text(action)
            os.write(fd, b"F")
            read_until(fd, b"q quit")
            os.write(fd, b"F")
            report = read_until(fd, b"Esc close")
            assert expected in report and b"1 unverified" in report, report
        gate.write_text("stall")
        os.write(fd, b"F")
        read_until(fd, b"q quit")
        log.write_text("")
        os.write(fd, b"F")
        read_until(fd, b"Reading Git")
        os.write(fd, b"\x1b")
        read_until(fd, b"Git cancelled")
        gate.write_text("")
        many[0].write_text("post review edit\n")
        (root / "unexpected").write_text("extra\n")
        os.write(fd, b"F")
        report = read_until(fd, b"Esc close")
        assert b"Displayed patch differs" in report and b"New path" in report, report
    print("Final check, failed reads, oversized patches, cancellation and edits passed")
