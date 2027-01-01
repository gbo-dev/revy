"""Check Git comparisons and live changes against a real temporary working tree."""

from contextlib import contextmanager
from functools import partial
import fcntl
import os
from pathlib import Path
import pty
import re
import struct
import subprocess
import tempfile
import termios

from terminal import EXE, read_until as read_raw_until

read_until = partial(read_raw_until, strip_styles=True)


@contextmanager
def viewer(root, *args, width=120, height=24):
    master, slave = pty.openpty()
    fcntl.ioctl(slave, termios.TIOCSWINSZ, struct.pack("HHHH", height, width, 0, 0))
    env = dict(os.environ, XDG_CONFIG_HOME=str(root / ".git" / "test-config"), TERM="xterm-256color", XDG_STATE_HOME=str(root.parent / "state"))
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


def git(*args):
    subprocess.run(["git", "-c", "user.name=Test", "-c", "user.email=test@example.com",
                    *args], cwd=root, check=True)


with tempfile.TemporaryDirectory() as directory:
    root = Path(directory) / "repo"
    root.mkdir()

    git("init", "-q")
    file = root / "story.txt"
    for text in ["ORIGINAL", "COMMITTED"]:
        file.write_text(text + "\n")
        git("add", ".")
        git("commit", "-qm", text)
    for args in [("statasdasd",), ("show", "missing"), ("missing..@",),
                 ("--stacked", "missing..@"), ("feedback", "missing")]:
        bad = subprocess.run([EXE, *args], cwd=root, capture_output=True, timeout=3)
        assert bad.returncode == 1 and not bad.stdout, bad
        assert args[-1].encode() in bad.stderr and b"revy --help" in bad.stderr, bad
        assert b"blood failure" not in bad.stderr, bad
    clean = subprocess.run([EXE], cwd=root, capture_output=True, check=True)
    assert clean.stdout == b"No changes\n", clean
    master, slave = pty.openpty()
    try:
        before = termios.tcgetattr(slave)
        clean = subprocess.run([EXE], cwd=root, stdin=slave, stdout=slave, stderr=slave, timeout=3, check=True)
        assert termios.tcgetattr(slave) == before
        assert read_until(master, b"No changes") == b"No changes\r\n"
    finally:
        os.close(master)
        os.close(slave)
    # The second path disappears from the diff between listing and opening it.
    first = root / "first.txt"
    first.write_text("STILL_CHANGED\n")
    git("add", "first.txt")
    last = root / "z.txt"
    last.write_text("NEXT_REMAINING\n")
    file.write_text("TEMPORARY\n")
    with viewer(root) as fd:
        read_until(fd, b"q quit")
        file.write_text("COMMITTED\n")
        os.write(fd, b"\x0a")
        read_until(fd, b"NEXT_REMAINING")
    last.unlink()
    file.write_text("TEMPORARY\n")
    with viewer(root) as fd:
        read_until(fd, b"q quit")
        file.write_text("COMMITTED\n")
        git("restore", "--staged", "first.txt")
        first.unlink()
        os.write(fd, b"\x0a")
        read_until(fd, b"No changes")
    (root / "only.txt").write_text("ONLY_UNTRACKED\n")
    with viewer(root) as fd:
        read_until(fd, b"ONLY_UNTRACKED")
    (root / "only.txt").unlink()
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
        os.write(fd, b"r")
        clean = read_until(fd, b"q quit")
        assert b"No changes" in clean and b"Esc previous patch" in clean
        os.write(fd, b"\x1b")
        assert b"MANUAL" in read_until(fd, b"read-only")
        os.write(fd, b"vmi\x1b")
        read_until(fd, b"Esc previous patch")
        file.write_text("BACK_AGAIN\n")
        os.write(fd, b"r")
        read_until(fd, b"BACK_AGAIN")
    file.write_text("COMMITTED\n")
    with viewer(root, "--watch") as fd:
        read_until(fd, b"No changes")
        file.write_text("INITIAL\n")
        read_until(fd, b"INITIAL")
        temp = root / "save.tmp"
        temp.write_text("REPLACED\n")
        temp.replace(file)
        assert b"REPLACED" not in read_until(fd, b"File updated")
        os.write(fd, b"r")
        read_until(fd, b"REPLACED")
        file.write_text("COMMITTED\n")
        read_until(fd, b"No longer in diff")
        os.write(fd, b"r")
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

    # The replacement has one logical row but fills several unified screens.
    file.write_text("x" * 2000 + " WRAPPED_MATCH tail\n")
    with viewer(root, "--wrap", width=80, height=6) as fd:
        read_until(fd, b"q quit")
        os.write(fd, b"/WRAPPED_MATCH\r")
        read_until(fd, b"tail")
        os.write(fd, b"i")
        read_until(fd, b"Note new 1")
        os.write(fd, b"\x1b")
        read_until(fd, b"Esc clear")
        os.write(fd, b"/COMMITTED\r")
        read_until(fd, b"COMMITTED")
        os.write(fd, b"i")
        read_until(fd, b"Note old 1")
        os.write(fd, b"\x1b")
        read_until(fd, b"Esc clear")
    print("Wrapped unified search and note coordinates passed")

    # Full context merges the Git hunks. The viewer must retain both stops.
    lines = [f"source_{i:03}\n" for i in range(120)]
    lines[0] = "BEGIN_FILE\n"
    lines[21] = "func firstSection()\n"
    lines[91] = "func secondSection()\n"
    file.write_text("".join(lines))
    git("add", "story.txt")
    git("commit", "-qm", "distant changes")
    lines[25] = "first replacement\n"
    lines[95] = "second replacement\n"
    file.write_text("".join(lines))
    for width in [80, 96, 120, 160]:
        with viewer(root, width=width) as fd:
            frame = read_until(fd, b"q quit")
            assert (b"Unified" in frame) == (width == 80)
            assert (b"[1] Files" in frame) == (width >= 120)
            assert b"first replacement" in frame and b"second replacement" in frame
            assert b"63 unchanged lines" in frame
            assert b"firstSection" in frame and b"secondSection" in frame, frame
    with viewer(root, width=80, height=6) as fd:
        read_until(fd, b"q quit")
        os.write(fd, b"Jj")
        read_until(fd, b"second replacement")
        os.write(fd, b"=")
        read_until(fd, b"Old")
        os.write(fd, b"U")
        read_until(fd, b"Unified")
        os.write(fd, b"?")
        read_until(fd, b"Tab more")
        os.write(fd, b"\t")
        read_until(fd, b"All shortcuts")
        os.write(fd, b"/Ctrl+k")
        read_until(fd, b"Ctrl+j/Ctrl+k files")
        os.write(fd, b"q")
        read_until(fd, b"No shortcuts found")
        os.write(fd, b"\x7f")
        read_until(fd, b"Ctrl+j/Ctrl+k files")
        os.write(fd, b"\x1b")
        read_until(fd, b"All shortcuts")
        os.write(fd, b"j" * 24)
        read_until(fd, b"theme")
        os.write(fd, b"?")
        read_until(fd, b"Unread")
    with viewer(root) as fd:
        frame = read_until(fd, b"q quit")
        assert b"@@" not in frame and b"[2] Old" in frame and "│".encode() not in frame
        os.write(fd, b"mo")
        read_until(fd, b"Only this hunk remains")
        os.write(fd, b"Ko")
        read_until(fd, b"2/2 hunks")
        os.write(fd, b"mo")
        read_until(fd, b"All hunks viewed")
        os.write(fd, b"K")
        read_until(fd, b"1/2 hunks")
        os.write(fd, b"\r")
        read_until(fd, b"Local")
        os.write(fd, b"aJ")
        read_until(fd, b"2/2 hunks")
        os.write(fd, b"Kgg")
        read_until(fd, b"BEGIN_FILE")
        os.write(fd, b"a")
        read_until(fd, b"Hunks")
        lines[10] = "edited between reads\n"
        file.write_text("".join(lines))
        os.write(fd, b"a")
        read_until(fd, b"File changed")
    with viewer(root, "--borders") as fd:
        frame = read_until(fd, b"q quit")
        assert b"Changed" in frame
        assert all(glyph.encode() in frame for glyph in "┌┬┐│└┴┘")
        assert b"story.txt" in frame and b"+3" in frame
        os.write(fd, b"]")
        read_until(fd, b"New")
        os.write(fd, b"?")
        read_until(fd, b"Tab more")
        os.write(fd, b"\t")
        read_until(fd, b"All shortcuts")
        os.write(fd, b"\t")
        read_until(fd, b"Keybindings")
        os.write(fd, b"/THEME")
        read_until(fd, b"cycle theme")
        os.write(fd, b"\x1b")
        read_until(fd, b"Keybindings")
        os.write(fd, b"?=")
        assert b"Old" in read_until(fd, b"q quit")
    print("Context, stale identities, pane selection and help passed")

    (root / "added.txt").write_text("UNTRACKED\n")
    # Ctrl+j (LF) and Enter (CR) are distinct in the review loop.
    with viewer(root) as fd:
        read_until(fd, b"q quit")
        os.write(fd, b"\x0a")
        read_until(fd, b"UNTRACKED")
        os.write(fd, b"\x0b")
        read_until(fd, b"first replacement")
        os.write(fd, b"1j")
        read_until(fd, b"UNTRACKED")
        os.write(fd, b"\r ")
        read_until(fd, b"first replacement")  # Known changed file takes priority.
        os.write(fd, b"O")
        read_until(fd, b"PATH_ONLY")

    with viewer(root) as fd:
        frame = read_until(fd, b"q quit")
        assert "▼".encode() in frame and b"data.txt" in frame
        os.write(fd, b"1jj\r")
        read_until(fd, "▶".encode())
        os.write(fd, b"j")
        read_until(fd, b"MIDDLE_SOURCE")
        os.write(fd, b"k\r")
        read_until(fd, "▼".encode())
        os.write(fd, b"j")
        read_until(fd, b"PATH_ONLY")
        os.write(fd, b"-")
        read_until(fd, "▶".encode())
        os.write(fd, b"-")
        read_until(fd, "▼".encode())

    file.write_text("unchanged\n" * 100001)
    git("add", "story.txt")
    git("commit", "-qm", "large context")
    file.write_text("changed\n" + "unchanged\n" * 100000)
    with viewer(root) as fd:
        read_until(fd, b"q quit")
        os.write(fd, b"a")
        read_until(fd, b"Context exceeds")
    print("File shortcuts and context limit passed")

    config = root / ".git" / "test-config" / "revy" / "config"
    config.parent.mkdir(parents=True)
    config.write_text("file_width = 24\nold_percent = 40\nborders = true\n")
    with viewer(root) as fd:
        frame = read_until(fd, b"q quit")
        assert "┬".encode() in frame
        for name in (b"Revy", b"Terminal", b"GorgeousBox"):
            os.write(fd, b"T")
            read_until(fd, name)
    with viewer(root, "--no-borders") as fd:
        assert "┬".encode() not in read_until(fd, b"q quit")
    config.write_text("old_percent = 0\n")
    with viewer(root) as fd:
        frame = read_until(fd, b"q quit")
        assert b"Invalid Revy config" in frame and "┬".encode() not in frame
    print("XDG config, flag precedence and invalid layout recovery passed")

    config.unlink()
    # The committed context fixture is itself too large to project in history.
    with viewer(root, "show", "HEAD") as fd:
        frame = read_until(fd, b"q quit")
        assert b"Oversized patch" in frame and b"Inspect this patch in Git" in frame
    file.write_text("stack base\n" * 10)
    # Local-only GitHub-style pull ref, with a known base and two commits.
    git("add", "story.txt")
    git("commit", "-qm", "base for stack")
    git("branch", "stack-base")
    for value in ["STACK_ONE", "STACK_TWO"]:
        file.write_text(value + "\n")
        git("add", "story.txt")
        git("commit", "-qm", value)
    with viewer(root, "--stacked", "stack-base..HEAD") as fd:
        frame = read_until(fd, b"q quit")
        assert b"STACK_ONE" in frame and b"1/2" in frame
        os.write(fd, b">")
        # A partial repaint can reuse both the STACK_ prefix and the /2 suffix.
        read_until(fd, b"TWO")
        os.write(fd, b"<")
        read_until(fd, b"stack base")
    git("remote", "add", "origin", str(root))
    git("update-ref", "refs/pull/42/head", "HEAD")
    with viewer(root, "pr", "42", "stack-base") as fd:
        frame = read_until(fd, b"q quit")
        assert b"PR #42" in frame and b"STACK_TWO" in frame
        os.write(fd, b"e")
        read_until(fd, b"read-only")
    print("Stack navigation and local PR snapshot passed")

    # Notes stay local and cannot silently follow the next patch.
    with viewer(root, "pr", "42", "stack-base") as fd:
        read_until(fd, b"q quit")
        os.write(fd, b"iCheck this line\r")
        read_until(fd, b"Note saved locally")
    with viewer(root, "pr", "42", "stack-base") as fd:
        read_until(fd, b"q quit")
        os.write(fd, b"I")
        read_until(fd, b"Check this line")
        os.write(fd, b"\r")
        read_until(fd, b"Check this line")
    file.write_text("long " * 25 + "WRAPPED_END\n")
    with viewer(root) as fd:
        read_until(fd, b"q quit")
        os.write(fd, b"I")
        read_until(fd, b"No notes on this patch")
        os.write(fd, b"w")
        # The right margin can wrap the last letter onto another terminal row.
        frame = read_until(fd, b"q quit")
        text = re.sub(rb"\x1b\[[0-9;]*[A-Za-z]|[\r\n]", b"", frame)
        assert b"WRAPPED_END" in text, frame
        os.write(fd, b"V")
        read_until(fd, b"j/k extend")
        os.write(fd, b"hy")
        read_until(fd, b"U1RBQ0tfVFdP")  # OSC 52 payload for STACK_TWO
    print("Local notes, soft wrap and selection clipboard passed")

with tempfile.TemporaryDirectory() as directory:
    root = Path(directory) / "repo"
    root.mkdir()
    git("init", "-q")
    git("commit", "--allow-empty", "-qm", "base")
    for name in ["alpha", "bravo", "charlie"]:
        (root / name).write_text(name.upper() + "\n")
    with viewer(root) as fd:
        assert b"0/3 viewed" in read_until(fd, b"q quit")
        for token in [b"BRAVO", b"CHARLIE", b"All files viewed"]:
            os.write(fd, b" ")
            read_until(fd, token)
    (root / "charlie").write_text("REVISED\n")
    with viewer(root) as fd:
        assert b"1/3 viewed" in read_until(fd, b"q quit")
        os.write(fd, b"O")
        read_until(fd, b"REVISED")
        os.write(fd, b"O")
        read_until(fd, b"Only this file remains")
    print("Outstanding queue and pending verification passed")

with tempfile.TemporaryDirectory() as directory:
    root = Path(directory) / "repo"
    root.mkdir()
    git("init", "-q")
    file = root / "story.txt"
    source = [f"line_{n:03}\n" for n in range(90)]
    source[36] = "UPPER_EDGE\n"
    source[58] = "LOWER_EDGE\n"
    base = "".join(source)
    file.write_text(base)
    git("add", ".")
    git("commit", "-qm", "base")
    source[40] = "FIRST_VERSION\n"
    file.write_text("".join(source))
    with viewer(root, "--watch") as fd:
        read_until(fd, b"q quit")
        os.write(fd, b"a")
        read_until(fd, b"Full")
        os.write(fd, b"k")
        read_until(fd, b"UPPER_EDGE")
        source[40] = "SECOND_VERSION\n"
        file.write_text("".join(source))
        assert b"SECOND_VERSION" not in read_until(fd, b"File updated")
        (root / "added.txt").write_text("NEW_PATH\n")
        assert b"SECOND_VERSION" not in read_until(fd, b"added.txt")
        os.write(fd, b"v")
        read_until(fd, b"Viewed snapshot")
        os.write(fd, b"j")
        read_until(fd, b"LOWER_EDGE")
        os.write(fd, b"r")
        frame = read_until(fd, b"1 changed")
        assert b"SECOND_VERSION" in frame
        file.write_text(base)
        read_until(fd, b"No longer in diff")
        os.write(fd, b"O")
        read_until(fd, b"NEW_PATH")
        os.write(fd, b"f")
        assert b"story.txt" not in read_until(fd, b"Enter open")
        os.write(fd, b"\x1b")
        read_until(fd, b"NEW_PATH")
    print("Watch retains the displayed patch, context and exact viewed identity")

with tempfile.TemporaryDirectory() as directory:
    root = Path(directory) / "repo"
    root.mkdir()
    git("init", "-q")
    for value in ["BASE", "PINNED", "UPDATED"]:
        for name in ["a", "b"]:
            token = value.lower() if name == "a" else value
            (root / name).write_text(f"{token}-{name}\n")
        git("add", ".")
        git("commit", "-qm", value)
    git("branch", "start", "HEAD~2")
    pinned = subprocess.check_output(["git", "rev-parse", "HEAD~1"], cwd=root)[:8]
    for args in [("show", "moving"), ("start..moving",), ("start...moving",)]:
        git("branch", "-f", "moving", "HEAD~1")
        with viewer(root, *args) as fd:
            frame = read_until(fd, b"q quit")
            assert pinned in frame and b"pinned-a" in frame
            git("branch", "-f", "moving", "HEAD")
            os.write(fd, b"F")
            assert b"Reference moved" in read_until(fd, b"Esc close")
            os.write(fd, b"F")
            read_until(fd, b"q quit")
            os.write(fd, b"\x0a")
            read_until(fd, b"PINNED")  # Only b uses uppercase. The unchanged dash may be skipped.
            os.write(fd, b"r")
            read_until(fd, b"UPDATE")
            git("branch", "-D", "moving")
            os.write(fd, b"r")
            read_until(fd, b"refresh failed")
            os.write(fd, b"\x0b")
            read_until(fd, b"updated")  # Only a uses lowercase.
    print("Moving historical references stay pinned until successful refresh")

with tempfile.TemporaryDirectory() as directory:
    root = Path(directory) / "repo"
    root.mkdir()
    git("init", "-q")
    (root / "app.go").write_text("ORIGINAL\n")
    (root / "app_test.go").write_text("REMOVED_TEST\n")
    git("add", ".")
    git("commit", "-qm", "scope base")
    (root / "app.go").write_text("APP_SOURCE\nSECOND_LINE\n")
    (root / "app_test.go").unlink()
    (root / "new_test.go").write_text("ADDED_TEST\n")
    (root / "package.json").write_text("{}\n")
    (root / "big.bin").write_bytes(b"x" * 1048577)
    for width in [80, 120]:
        with viewer(root, width=width) as fd:
            read_until(fd, b"q quit")
            os.write(fd, b"S")
            report = read_until(fd, b"Esc close")
            assert b"Scope  5 files  ~+4 -2" in report, report
            assert b"Source" in report and b"Tests" in report and b"Dependencies" in report
            assert (b"app.go" in report) == (width == 120)
            os.write(fd, b"j\r")
            paths = read_until(fd, b"Esc groups")
            assert b"new_test.go" in paths and b"app_test.go" in paths, paths
            os.write(fd, b"j\r")
            read_until(fd, b"ADDED_TEST")
            os.write(fd, b"S")
            read_until(fd, b"Esc close")
            os.write(fd, b"\x1b")
            read_until(fd, b"ADDED_TEST")
    print("Scope groups, partial totals and file jumps passed")

with tempfile.TemporaryDirectory() as directory:
    root = Path(directory) / "repo"
    root.mkdir()
    git("init", "-q")
    (root / "old.go").write_text("package demo\n")
    lines = [f"// line {i}\n" for i in range(30)]
    (root / "other.go").write_text("".join(lines))
    git("add", ".")
    git("commit", "-qm", "before moves")
    git("mv", "old.go", "a.go")
    git("mv", "other.go", "b.go")
    lines[14] = "// edited in transit\n"
    (root / "b.go").write_text("".join(lines))
    with viewer(root) as fd:
        frame = read_until(fd, b"q quit")
        assert b"Renamed without content changes" in frame and "old.go → a.go".encode() in frame, frame
        os.write(fd, b"S")
        report = read_until(fd, b"Esc close")
        assert b"Scope  2 files  +1 -1  2 renamed" in report and b"other.go" in report, report
        os.write(fd, b"S ")
        read_until(fd, b"edited in transit")
        os.write(fd, b"a")
        read_until(fd, b"line 29")
        os.write(fd, b"vr")
        read_until(fd, b"2/2 viewed  0 changed")
        os.write(fd, b"F")
        report = read_until(fd, b"Esc close")
        assert b"All files reviewed" in report and b"2 viewed" in report, report
    with viewer(root) as fd:
        read_until(fd, b"q quit")
        (root / "b.go").write_text("unrelated rewrite\n")
        os.write(fd, b"\x0a")
        read_until(fd, b"Rename changed")
        os.write(fd, b"r")
        read_until(fd, b" unread")
        (root / "b.go").write_text("".join(lines))
    git("add", ".")
    git("commit", "-qm", "move files")
    for args in [("show",), ("HEAD~1..HEAD",)]:
        with viewer(root, *args) as fd:
            frame = read_until(fd, b"q quit")
            assert b"Renamed without content changes" in frame and b"Viewed" in frame, frame
            os.write(fd, b"\x0a")
            read_until(fd, b"edited in transit")
    print("Exact and edited renames, scope, context, verification and history passed")
    lines[14] = "// next edit\n"
    (root / "b.go").write_text("".join(lines))
    with viewer(root) as fd:
        read_until(fd, b"q quit")
        (root / "a.go").write_text("package distractor\n")
        git("mv", "b.go", "z.go")
        os.write(fd, b"r")
        read_until(fd, "→ z.go".encode())
    print("Refresh follows a staged rename and rejects stale pairs")

# Above the exhaustive matching limit, keep exact moves and every unmatched path.
with tempfile.TemporaryDirectory() as directory:
    root = Path(directory) / "repo"
    root.mkdir()
    git("init", "-q")
    for i in range(202):
        (root / f"before-{i}").write_text(f"stable content for file {i}\nold\n")
    git("add", ".")
    git("commit", "-qm", "large inventory")
    for i in range(202):
        source = root / f"before-{i}"
        target = root / f"after-{i}"
        source.rename(target)
        if i:
            target.write_text(f"stable content for file {i}\nnew\n")
    git("add", "-A")
    with viewer(root) as fd:
        read_until(fd, b"q quit")
        os.write(fd, b"S")
        report = read_until(fd, b"Esc close")
        assert b"Scope  403 files  +402 -402  1 renamed" in report, report
    print("Large inventories retain exact moves and unmatched paths")

with tempfile.TemporaryDirectory() as directory:
    root = Path(directory) / "repo"
    root.mkdir()
    git("init", "-q")
    huge = root / "a.txt"
    dense = root / "b.txt"
    small = root / "c.txt"
    for path in (huge, dense, small):
        path.write_text("base\n")
    git("add", ".")
    git("commit", "-qm", "base")
    huge.write_text("RESTORED_PATCH\n")
    dense.write_text("SECOND_PATCH\n")
    small.write_text("SEARCH_TARGET\n")
    with viewer(root) as fd:
        read_until(fd, b"q quit")
        os.write(fd, b"v")
        read_until(fd, b"Viewed")
    huge.write_bytes(b"SECRET_PREFIX" + b"x" * (8 * 1024 * 1024))
    dense.write_text("x\n" * 100001)
    with viewer(root) as fd:
        frame = read_until(fd, b"q quit")
        assert b"Oversized patch" in frame and b"SECRET_PREFIX" not in frame, frame[-500:]
        os.write(fd, b"v")
        read_until(fd, b"Cannot mark an oversized patch")
        os.write(fd, b"i")
        read_until(fd, b"Notes unavailable")
        os.write(fd, b"F")
        read_until(fd, b"2 oversized")
        os.write(fd, b"\x1b")
        read_until(fd, b"Oversized patch")
        os.write(fd, b"/SEARCH_TARGET\r")
        read_until(fd, b"skipped oversized patches")
        os.write(fd, b"\x1b")
        read_until(fd, b"q quit")
        os.write(fd, b"\x0b")
        read_until(fd, b"Oversized patch")
        dense.write_text("RECOVERED_SOURCE\n")
        os.write(fd, b"r")
        read_until(fd, b"RECOVERED_SOURCE")
        os.write(fd, b"\x0b")
        read_until(fd, b"Oversized patch")
        huge.write_text("RESTORED_PATCH\n")
        os.write(fd, b"r")
        read_until(fd, b"1/3 viewed")
    print("Oversized byte and line limits, search, final check and mark recovery passed")

with tempfile.TemporaryDirectory() as directory:
    root = Path(directory) / "repo"
    root.mkdir()
    git("init", "-q")
    with viewer(root, "status") as fd:
        read_until(fd, b"Working tree")
        os.write(fd, b"\r")
        read_until(fd, b"No commits yet")
    for subject in ["first match", "feat(ui)!: middle", "last match"]:
        (root / "story").write_text(subject.upper() + "\n")
        git("add", "story")
        git("commit", "-qm", subject)
    with viewer(root, "status") as fd:
        frame = read_until(fd, b"q quit")
        assert b"no upstream" in frame and b"clean" in frame and b"Unpushed" not in frame
        os.write(fd, b"\r")
        read_until(fd, b"No changes")
        os.write(fd, b"j /match\x1b[B\r")
        read_until(fd, b"1/3 ")
        os.write(fd, b">")
        read_until(fd, b"MIDDLE")
        os.write(fd, b"\x1b")
        read_until(fd, b"Range 3")
        os.write(fd, b"\x1b")
        read_until(fd, b"Esc cancel")
        os.write(fd, b"\x1b")
        read_until(fd, b"q quit")
    with viewer(root, "status", height=10) as fd:
        frame = read_until(fd, b"q quit")
        assert b"feat(ui)!: middle" in frame and b"first match" not in frame
        os.write(fd, b"G")
        read_until(fd, b"first match")
    git("branch", "base", "HEAD~2")
    git("branch", "--set-upstream-to=base")
    (root / "story").write_text("LOCAL EDIT\n")
    with viewer(root) as fd:
        read_until(fd, b"s status")
        os.write(fd, b"s")
        read_until(fd, b"w worktree")
        os.write(fd, b"\x1b")
        read_until(fd, b"LOCAL EDIT")
        os.write(fd, b"s")
        read_until(fd, b"w worktree")
        os.write(fd, b"w")
        read_until(fd, b"LOCAL EDIT")
        os.write(fd, b"\x1b")
        read_until(fd, b"w worktree")
    with viewer(root, "status") as fd:
        frame = read_until(fd, b"q quit")
        assert b"Unpushed" in frame and b"+2 -0" in frame and b"1 tracked" in frame
        assert b"a all unpushed" in frame
        os.write(fd, b"a")
        diff = read_until(fd, b"Esc status")
        assert b"FIRST MATCH" in diff and b"LAST MATCH" in diff
        assert b"LOCAL EDIT" not in diff and b"MIDDLE" not in diff
        os.write(fd, b"\x1b")
        read_until(fd, b"Space range")
        os.write(fd, b"\r")
        read_until(fd, b"LAST MATCH")
        os.write(fd, b"\x1b")
        read_until(fd, b"Space range")
        os.write(fd, b"g\r")
        read_until(fd, b"LOCAL EDIT")
        os.write(fd, b"\x1b")
        read_until(fd, b"Space range")
        os.write(fd, b"/nomatchxyz")
        read_until(fd, b"No matching commits")
        os.write(fd, b"\x1b")
        read_until(fd, b"Space range")
        middle = subprocess.check_output(["git", "rev-parse", "HEAD~1"], cwd=root).strip()
        os.write(fd, b"/" + middle[:10])
        read_until(fd, b"Esc clear")
        os.write(fd, b"\x1b")
        read_until(fd, b"Space range")
        os.write(fd, b"\r")
        read_until(fd, middle[:8])
        os.write(fd, b"\x1b")
        read_until(fd, b"Space range")
        (root / "story").write_text("LAST MATCH\n")
        os.write(fd, b"r")
        read_until(fd, b"clean")
    print("Status, upstream, worktree, commit search and inclusive stack passed")

with tempfile.TemporaryDirectory() as directory:
    root = Path(directory) / "repo"
    root.mkdir()
    git("init", "-q")
    story = root / "story"
    for value in ("BASE", "FIRST", "SECOND"):
        story.write_text(value + "\n")
        git("add", "story")
        git("commit", "-qm", value)
    git("branch", "base", "HEAD~2")
    git("branch", "--set-upstream-to=base")
    with viewer(root, "show", "HEAD") as fd:
        read_until(fd, b"Unread")
        os.write(fd, b"v")
        read_until(fd, b"Viewed")
    with viewer(root, "status") as fd:
        read_until(fd, b"a all unpushed")
        os.write(fd, b"a")
        read_until(fd, b"Unread")
        os.write(fd, b"R")
        read_until(fd, b"0 changed  0 partial  1 unread")
        os.write(fd, b"v")
        read_until(fd, b"Viewed")
    # Same patches reached through different comparisons.
    for args in [("HEAD~1..HEAD",), ("base...HEAD",), ("show", "HEAD")]:
        with viewer(root, *args) as fd:
            read_until(fd, b"Viewed")
    story.write_text("THIRD\n")
    with viewer(root) as fd:
        read_until(fd, b"Unread")
    git("commit", "-qam", "third")
    with viewer(root, "status") as fd:
        read_until(fd, b"a all unpushed")
        os.write(fd, b"a")
        read_until(fd, b"Changed")
        os.write(fd, b"v")
        read_until(fd, b"Viewed")
        os.write(fd, b"u")
        read_until(fd, b"Undid review mark")
        os.write(fd, b"R")
        read_until(fd, b"1 changed")
    with viewer(root, "show", "HEAD~1") as fd:
        read_until(fd, b"Viewed")
    print("Exact patch reuse, comparison-specific change detection and undo passed")
