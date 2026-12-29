"""Unit tests for the PHP sandbox and assertion engine."""

from debugdungeon.sandbox import PhpSandbox

sb = PhpSandbox()


def test_php_available():
    assert sb.available, "PHP must be installed for the game and tests"


def test_output_assertion_pass():
    r = sb.run('<?php\necho "hi";', [{"type": "output", "expected": "hi"}])
    assert r.ok and r.passed


def test_output_assertion_fail():
    r = sb.run('<?php\necho "bye";', [{"type": "output", "expected": "hi"}])
    assert r.ok and not r.passed


def test_parse_error_reported_with_line():
    r = sb.run('<?php\necho "unterminated;\n', [{"type": "output", "expected": "x"}])
    assert r.ok and not r.passed
    assert r.error and r.error["class"] == "ParseError"


def test_infinite_loop_is_killed():
    r = sb.run("<?php\nwhile (true) {}\n", [{"type": "no_error", "desc": "d"}])
    assert not r.passed
    assert r.error is not None  # PHP max_execution_time or our wall timeout


def test_warnings_captured():
    r = sb.run("<?php\necho $ghost;\n", [{"type": "no_warnings", "desc": "d"}])
    assert not r.passed
    assert any("ghost" in w["message"] for w in r.warnings)


def test_function_assertion_with_multiple_inputs():
    code = "<?php\nfunction add($a, $b) { return $a + $b; }\n"
    tests = [{"type": "function", "call": "add(2,3)", "expected": 5, "desc": "d"},
             {"type": "function", "call": "add(-1,1)", "expected": 0, "desc": "d"}]
    assert sb.run(code, tests).passed


def test_throws_assertion():
    code = "<?php\nfunction boom() { throw new ValueError('x'); }\n"
    assert sb.run(code, [{"type": "throws", "call": "boom()",
                          "exception": "ValueError", "desc": "d"}]).passed
    assert not sb.run(code, [{"type": "throws", "call": "boom()",
                              "exception": "TypeError", "desc": "d"}]).passed


def test_early_exit_never_passes():
    r = sb.run('<?php\necho "hi"; exit;', [{"type": "output", "expected": "hi"}])
    assert r.ok and not r.passed
    assert r.error["class"] == "EarlyExit"


def test_code_contains_checks_source_not_output():
    code = '<?php\necho "safe";\n'
    assert sb.run(code, [{"type": "code_contains", "expected": "echo", "desc": "d"}]).passed
    assert not sb.run(code, [{"type": "code_contains", "expected": "prepare", "desc": "d"}]).passed


def test_network_and_exec_disabled():
    r = sb.run("<?php\nvar_dump(function_exists('shell_exec') && "
               "is_callable('shell_exec'));\nshell_exec('echo pwned');",
               [{"type": "no_error", "desc": "d"}])
    assert not r.passed  # calling a disabled function is an error


def test_open_basedir_jail():
    r = sb.run("<?php\necho file_get_contents('C:/Windows/win.ini');",
               [{"type": "no_warnings", "desc": "d"}])
    assert not r.passed  # open_basedir blocks reads outside the run dir
