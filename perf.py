"""Measure the viewer through a real terminal, without third-party dependencies."""

import fcntl
import os
from pathlib import Path
import pty
import select
import statistics
import struct
import subprocess
import sys
import tempfile
import termios
import time

EXE = Path(__file__).with_name("revy").resolve()


def fixture(root, suffix):
    def git(*args):
        subprocess.run(["git", *args], cwd=root, check=True)

    git("init", "-q")
    path = root / f"a.{suffix}"
    code = suffix != "txt"
    path.write_text(("before(42, true); // old\n" if code else "before\n") * 2000)
    git("add", path.name)
    git("-c", "user.name=Test", "-c", "user.email=test@example.com",
        "commit", "-qm", "base")
    path.write_text(("after(99, false); // new\n" if code else "after\n") * 2000)
    for i in range(31):
        (root / f"b{i:02}.txt").write_text("UNTRACKED\n")


def read_until(fd, token):
    deadline = time.monotonic() + 3
    data = bytearray()
    while token not in data:
        remaining = max(0, deadline - time.monotonic())
        if not select.select([fd], [], [], remaining)[0]:
            raise RuntimeError(f"Missing {token!r}, last output {data[-160:]!r}")
        data.extend(os.read(fd, 65536))
    return data


def drain(fd, quiet):
    deadline = time.monotonic() + 1
    while select.select([fd], [], [], quiet)[0]:
        if time.monotonic() > deadline:
            raise RuntimeError("Terminal did not settle")
        os.read(fd, 65536)


def run(root, *, keys=b"", switch=False, idle=False):
    master, slave = pty.openpty()
    fcntl.ioctl(slave, termios.TIOCSWINSZ, struct.pack("HHHH", 36, 120, 0, 0))
    start = time.perf_counter()
    proc = subprocess.Popen([EXE], cwd=root, stdin=slave, stdout=slave, stderr=slave,
                            env=dict(os.environ, XDG_CONFIG_HOME=str(root / ".git" / "test-config"), TERM="xterm-256color"))
    samples = []
    try:
        frame = read_until(master, b"q quit")
        launch = (time.perf_counter() - start) * 1000
        if b"before" not in frame or b"after" not in frame:
            raise RuntimeError("Incomplete initial frame")
        if idle or keys:
            # Drain trailing cursor instructions before observing idle behavior.
            drain(master, 0.02)
            if idle and select.select([master], [], [], 1)[0]:
                raise RuntimeError("Unexpected output while idle")
        if keys:
            for key in keys:
                start = time.perf_counter()
                os.write(master, bytes([key]))
                if not select.select([master], [], [], 2)[0]:
                    raise RuntimeError("No motion response")
                samples.append((time.perf_counter() - start) * 1000)
                os.read(master, 65536)
                drain(master, 0.001)
        if switch:
            os.write(master, b"\x0c")
            read_until(master, b"UNTRACKED")
            os.write(master, b"\x08")
            read_until(master, b"before")
        os.write(master, b"q")
        read_until(master, b"\x1b[?1049l")
        _, status, usage = os.wait4(proc.pid, 0)
        proc.returncode = os.waitstatus_to_exitcode(status)
        if proc.returncode:
            raise RuntimeError(f"Viewer exited with {proc.returncode}")
        return launch, samples, usage
    finally:
        if proc.poll() is None:
            proc.kill()
            proc.wait()
        os.close(master)
        os.close(slave)


SCROLL = b"j" * 100 + b"k" * 100


def profile():
    workloads = [
        ("launch", {}),
        ("200 alternating scrolls", {"keys": b"jk" * 100}),
        ("200 scroll motions", {"keys": SCROLL}),
        ("two file switches", {"switch": True}),
        ("combined", {"keys": SCROLL, "switch": True}),
    ]
    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        fixture(root, "go")
        run(root)
        print("Go fixture, median of five processes, milliseconds")
        print(f"{'workload':22} {'launch':>8} {'user':>8} {'system':>8} {'CPU':>8}")
        for label, kwargs in workloads:
            runs = [run(root, **kwargs) for _ in range(5)]
            values = [(t, u.ru_utime * 1000, u.ru_stime * 1000,
                       (u.ru_utime + u.ru_stime) * 1000) for t, _, u in runs]
            print(f"{label:22}", " ".join(f"{statistics.median(v):8.2f}" for v in zip(*values)))


def measure(suffix):
    print(f"Reviewing .{suffix}")
    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory)
        fixture(root, suffix)
        run(root)
        launches = [run(root)[0] for _ in range(5)]
        _, samples, usage = run(root, keys=SCROLL, switch=True, idle=True)
    rss_unit = 1 if sys.platform == "darwin" else 1024
    metrics = [
        ("launch median ms", statistics.median(launches), 50),
        ("motion p99 ms", sorted(samples)[197], 4),
        ("CPU ms", (usage.ru_utime + usage.ru_stime) * 1000, 150),
        ("peak RSS MiB", usage.ru_maxrss * rss_unit / 2**20, 24),
        ("binary MiB", EXE.stat().st_size / 2**20, 2),
    ]
    for name, value, limit in metrics:
        print(f"{name:20} {value:8.3f} / {limit}  {'PASS' if value <= limit else 'FAIL'}")
    return int(any(value > limit for _, value, limit in metrics))


if __name__ == "__main__":
    if sys.argv[1:] == ["--profile"]:
        profile()
        sys.exit(0)
    sys.exit(max(measure(ext) for ext in ("txt", "rs", "go")))
