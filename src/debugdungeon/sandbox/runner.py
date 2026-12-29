"""PHP sandbox: runs player code in a locked-down php-cli subprocess.

Every run gets a fresh scratch directory containing player.php, tests.json and
a copy of harness.php. The harness prints a JSON result after a marker line;
we parse it here. A Python-side wall-clock timeout backstops PHP's own
max_execution_time so infinite loops always come back as a friendly result.
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import uuid
from dataclasses import dataclass, field
from pathlib import Path

RESULT_MARKER = "@@DD_RESULT@@"

# Where a bundled PHP lives, by platform. The build vendors PHP into
# vendor/php/<key>/ and PyInstaller ships it under the same relative path.
_PLATFORM_KEY = {
    "win32": "win64",
    "darwin": "macos",
    "linux": "linux",
}.get(sys.platform, sys.platform)
_PHP_EXE = "php.exe" if sys.platform == "win32" else "php"

DISABLED_FUNCTIONS = ",".join([
    "exec", "passthru", "shell_exec", "system", "proc_open", "popen",
    "pcntl_exec", "curl_exec", "curl_init", "curl_multi_exec",
    "fsockopen", "stream_socket_client", "mail", "putenv", "dl",
])

CREATE_NO_WINDOW = 0x08000000 if os.name == "nt" else 0


def _bundled_php_roots() -> list[Path]:
    """Candidate directories that may hold a vendored PHP, most-specific first."""
    roots: list[Path] = []
    # 1) PyInstaller unpacks bundled data under sys._MEIPASS
    meipass = getattr(sys, "_MEIPASS", None)
    if meipass:
        roots.append(Path(meipass))
        roots.append(Path(sys.executable).parent)  # onedir: next to the exe
    # 2) Running from source: <repo>/vendor/php/<platform>/
    roots.append(Path(__file__).resolve().parents[3])
    # 3) Installed layout: alongside the executable / app root
    roots.append(Path(sys.executable).parent)
    return roots


def find_php() -> str | None:
    """Locate a PHP CLI binary.

    Order: DD_PHP override → a PHP bundled with the app (so end users need
    nothing installed) → the system PATH.
    """
    env = os.environ.get("DD_PHP")
    if env and Path(env).exists():
        return env

    for root in _bundled_php_roots():
        cand = root / "vendor" / "php" / _PLATFORM_KEY / _PHP_EXE
        if cand.exists():
            return str(cand)

    return shutil.which("php")


@dataclass
class RunResult:
    ok: bool = False            # harness produced a parsable result
    passed: bool = False        # all assertions passed
    output: str = ""            # player's stdout (what echo printed)
    error: dict | None = None   # {class, message, line, file} or None
    warnings: list = field(default_factory=list)
    tests: list = field(default_factory=list)
    timed_out: bool = False
    raw: str = ""               # raw process stdout (debugging aid)
    duration_ms: int = 0

    @property
    def tests_passed(self) -> int:
        return sum(1 for t in self.tests if t.get("pass"))

    @property
    def tests_total(self) -> int:
        return len(self.tests)


class PhpSandbox:
    def __init__(self, php_path: str | None = None, base_dir: str | Path | None = None):
        self.php = php_path or find_php()
        if base_dir is None:
            base_dir = Path(tempfile.gettempdir()) / "debugdungeon-runs"
        self.base_dir = Path(base_dir)
        self.base_dir.mkdir(parents=True, exist_ok=True)
        self.harness_src = self._find_harness()

    @staticmethod
    def _find_harness() -> Path:
        """Locate harness.php in source or frozen (PyInstaller) layouts."""
        candidates = [Path(__file__).with_name("harness.php")]
        meipass = getattr(sys, "_MEIPASS", None)
        if meipass:
            candidates.append(Path(meipass) / "debugdungeon" / "sandbox" / "harness.php")
        for c in candidates:
            if c.exists():
                return c
        return candidates[0]

    @property
    def available(self) -> bool:
        return self.php is not None

    def run(self, code: str, tests: list | None = None, time_limit: float = 4.0) -> RunResult:
        """Execute player code + assertions. Never raises on player mistakes."""
        if not self.available:
            return RunResult(
                ok=False,
                error={
                    "class": "SandboxUnavailable",
                    "message": "PHP was not found. Install PHP and make sure "
                               "'php' is on your PATH (or set the DD_PHP env var).",
                    "line": 0, "file": "",
                },
            )

        run_dir = self.base_dir / f"run-{uuid.uuid4().hex[:12]}"
        run_dir.mkdir(parents=True, exist_ok=True)
        started = time.perf_counter()
        try:
            (run_dir / "player.php").write_text(code, encoding="utf-8", newline="\n")
            (run_dir / "tests.json").write_text(
                json.dumps(tests or []), encoding="utf-8", newline="\n")
            shutil.copyfile(self.harness_src, run_dir / "harness.php")

            cmd = [
                self.php,
                "-d", "error_reporting=E_ALL",
                "-d", "display_errors=0",
                "-d", "log_errors=0",
                "-d", "memory_limit=64M",
                "-d", "max_execution_time=3",
                "-d", f"open_basedir={run_dir}",
                "-d", f"disable_functions={DISABLED_FUNCTIONS}",
                "-d", "allow_url_fopen=0",
                "-d", "allow_url_include=0",
                "-d", f"session.save_path={run_dir}",
                "-d", "opcache.enable_cli=0",
                str(run_dir / "harness.php"),
            ]
            try:
                proc = subprocess.run(
                    cmd, capture_output=True, cwd=str(run_dir),
                    timeout=time_limit, creationflags=CREATE_NO_WINDOW,
                )
            except subprocess.TimeoutExpired as exc:
                partial = (exc.stdout or b"").decode("utf-8", "replace")
                return RunResult(
                    ok=True, passed=False, timed_out=True, raw=partial,
                    output=partial.split(RESULT_MARKER)[0][-2000:],
                    error={
                        "class": "Timeout",
                        "message": "The script never finished — a Loopwyrm has "
                                   "trapped it! (Probably an infinite loop: does "
                                   "your loop condition ever become false?)",
                        "line": 0, "file": "player.php",
                    },
                    duration_ms=int((time.perf_counter() - started) * 1000),
                )

            stdout = proc.stdout.decode("utf-8", "replace")
            return self._parse(stdout, started)
        finally:
            shutil.rmtree(run_dir, ignore_errors=True)

    def _parse(self, stdout: str, started: float) -> RunResult:
        duration = int((time.perf_counter() - started) * 1000)
        if RESULT_MARKER not in stdout:
            # Harness itself failed to speak — report what we saw.
            return RunResult(
                ok=False, raw=stdout, duration_ms=duration,
                output=stdout[-2000:],
                error={
                    "class": "HarnessError",
                    "message": "The sandbox produced no result. Raw output is shown.",
                    "line": 0, "file": "",
                },
            )
        head, _, tail = stdout.rpartition(RESULT_MARKER)
        try:
            data = json.loads(tail.strip())
        except json.JSONDecodeError:
            return RunResult(
                ok=False, raw=stdout, duration_ms=duration,
                error={"class": "HarnessError",
                       "message": "Could not parse the sandbox result.",
                       "line": 0, "file": ""},
            )
        return RunResult(
            ok=True,
            passed=bool(data.get("passed")),
            output=str(data.get("output") or ""),
            error=data.get("error"),
            warnings=data.get("warnings") or [],
            tests=data.get("tests") or [],
            raw=stdout,
            duration_ms=duration,
        )
