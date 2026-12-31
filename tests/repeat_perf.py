"""Measure explicit mark verification in one long-lived review."""
import fcntl
import os
from pathlib import Path
import pty
import statistics
import struct
import subprocess
import sys
import tempfile
import termios
import time

from perf import mac_usage
from terminal import EXE, read_until


def sample(pid):
    if sys.platform == "darwin":
        user, children, resident = mac_usage(pid)
        return user + children, resident / 2**20
    # Linux proc(5), fields 14–17 and 24. Skip the parenthesized command.
    fields = Path(f"/proc/{pid}/stat").read_text().rsplit(")", 1)[1].split()
    cpu = sum(map(int, fields[11:15])) * 1000 / os.sysconf("SC_CLK_TCK")
    return cpu, int(fields[21]) * os.sysconf("SC_PAGE_SIZE") / 2**20


def watch_edits(root, fd, pid, files):
    read_until(fd, b"q quit")
    before, _ = sample(pid)
    start = time.perf_counter()
    for cycle in range(20):
        tmp = root / ".git" / "replacement"
        tmp.write_text(f"EDIT_{cycle:02}\n")
        tmp.replace(files[0])
        time.sleep(0.05)
    held = read_until(fd, b"File updated", strip_styles=True)
    assert b"EDIT_" not in held, held[-200:]
    os.write(fd, b"r")
    # A pending watch event can replace the refresh summary before repaint.
    read_until(fd, b"EDIT_19", strip_styles=True)
    after, resident = sample(pid)
    print(f"20 atomic saves plus refresh in {time.perf_counter() - start:.2f} s, "
          f"CPU {after - before:.1f} ms, RSS {resident:.2f} MiB")


def measure(root, fd, pid, files):
    read_until(fd, b"q quit")
    startup_cpu, startup_rss = sample(pid)
    os.write(fd, b" " * len(files))
    read_until(fd, b"All files viewed")
    for i in range(1000):
        (root / f"extra-{i:04}").write_text("extra\n")
    times = []
    cpu = []
    rss = []
    for cycle in range(8):
        for path in files[:cycle + 1]:
            path.write_text(f"revision {cycle}\n")
        before, _ = sample(pid)
        start = time.perf_counter()
        os.write(fd, b"r")
        expected = f"{63 - cycle}/1064 viewed  {cycle + 1} changed  0 partial  1000 unread"
        read_until(fd, expected.encode(), strip_styles=True)
        times.append((time.perf_counter() - start) * 1000)
        after, resident = sample(pid)
        cpu.append(after - before)
        rss.append(resident)
    print(f"64-file startup CPU {startup_cpu:.1f} ms, RSS {startup_rss:.2f} MiB")
    print(f"1064 files, 8 refreshes, median wall {statistics.median(times):.1f} ms, "
          f"median CPU {statistics.median(cpu):.1f} ms, sampled RSS {min(rss):.2f}–{max(rss):.2f} MiB")
    files[0].write_bytes(b"x" * (8 * 1024 * 1024 + 1))
    before, _ = sample(pid)
    os.write(fd, b"r")
    read_until(fd, b"56/1064 viewed  7 changed  0 partial  1000 unread  1 oversized")
    after, resident = sample(pid)
    print(f"Oversized reviewed file CPU {after-before:.1f} ms, RSS {resident:.2f} MiB")


with tempfile.TemporaryDirectory() as directory:
    root = Path(directory)
    files = [root / f"change-{i:02}" for i in range(64)]
    for path in files:
        path.write_text("before\n")
    for args in [["init", "-q"], ["add", "."], ["commit", "-qm", "base"]]:
        subprocess.run(["git", "-c", "user.name=Test", "-c", "user.email=test@example.com",
                        *args], cwd=root, check=True)
    for path in files:
        path.write_text("after\n")
    fd, slave = pty.openpty()
    fcntl.ioctl(slave, termios.TIOCSWINSZ, struct.pack("HHHH", 36, 140, 0, 0))
    env = dict(os.environ, TERM="xterm-256color", XDG_STATE_HOME=str(root / ".git/state"),
               XDG_CONFIG_HOME=str(root / ".git/config-home"))
    try:
        for workload, args in [(watch_edits, ["--watch"]), (measure, [])]:
            files[0].write_text("after\n")
            proc = subprocess.Popen([EXE, *args], cwd=root, stdin=slave, stdout=slave,
                                    stderr=slave, env=env)
            try:
                workload(root, fd, proc.pid, files)
                os.write(fd, b"q")
                read_until(fd, b"\x1b[?1049l")
                assert proc.wait(timeout=3) == 0
            finally:
                if proc.poll() is None:
                    proc.kill()
                    proc.wait()
    finally:
        os.close(fd)
        os.close(slave)
