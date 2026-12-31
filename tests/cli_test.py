"""Check the installed CLI contract without a terminal or a checkout."""

import re
import subprocess
import tempfile

from terminal import EXE

manifest = (EXE.parent / "package.blood").read_text()
version = re.search(r'^\s*version: "([^"]+)"', manifest, re.MULTILINE).group(1)

with tempfile.TemporaryDirectory() as root:
    def run(*args):
        return subprocess.run([EXE, *args], cwd=root, stdin=subprocess.DEVNULL,
                              capture_output=True, text=True, timeout=3)

    result = run("--version")
    assert result.returncode == 0 and not result.stderr, result
    assert result.stdout == f"revy {version}\n", result
    assert "--version" in run("--help").stdout
    assert run("--version", "HEAD").returncode == 2
