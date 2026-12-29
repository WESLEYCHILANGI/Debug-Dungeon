"""Guard the packaging-critical paths: PHP discovery, harness + content loading."""

import os
from pathlib import Path

from debugdungeon.content import _levels_dir, load_levels
from debugdungeon.sandbox import find_php
from debugdungeon.sandbox.runner import PhpSandbox, _PLATFORM_KEY


def test_find_php_returns_a_runnable_binary():
    php = find_php()
    assert php and Path(php).exists()


def test_dd_php_env_override_wins(tmp_path, monkeypatch):
    fake = tmp_path / ("php.exe" if os.name == "nt" else "php")
    fake.write_text("#!stub")
    monkeypatch.setenv("DD_PHP", str(fake))
    assert find_php() == str(fake)


def test_vendored_php_present_and_used():
    """The repo should have a vendored PHP for this platform after a build,
    and find_php must prefer it over system PHP when DD_PHP is unset."""
    vendor = (Path(__file__).resolve().parents[1] / "vendor" / "php"
              / _PLATFORM_KEY / ("php.exe" if os.name == "nt" else "php"))
    if not vendor.exists():
        import pytest
        pytest.skip("no vendored PHP (run tools/vendor_php.py)")
    os.environ.pop("DD_PHP", None)
    assert Path(find_php()).resolve() == vendor.resolve()


def test_harness_is_locatable():
    sb = PhpSandbox()
    assert sb.harness_src.exists(), "harness.php must be findable"


def test_levels_dir_exists_and_loads():
    assert _levels_dir().exists()
    assert len(load_levels()) >= 90


def test_vendored_php_runs_a_level_end_to_end():
    """Mirror of the frozen --selftest: a real level through the resolved PHP."""
    sb = PhpSandbox()
    if not sb.available:
        import pytest
        pytest.skip("no PHP")
    lv = next(x for x in load_levels() if x.type != "oracle")
    assert not sb.run(lv.code, lv.tests).passed        # bug exists
    assert sb.run(lv.solution, lv.tests).passed        # fix works
