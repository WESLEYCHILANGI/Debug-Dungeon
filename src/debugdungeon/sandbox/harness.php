<?php
/**
 * Debug Dungeon test harness.
 *
 * Includes player.php (the player's code), captures its output, warnings and
 * any thrown error (ParseError included), then evaluates the assertions
 * described in tests.json. Emits one JSON document after the @@DD_RESULT@@
 * marker. A shutdown handler guarantees the marker is emitted even if the
 * player's code calls exit()/die() or triggers an uncatchable fatal error.
 */

error_reporting(E_ALL);
ini_set('display_errors', '0');

$__DD = [
    'passed'   => false,
    'output'   => '',
    'error'    => null,
    'warnings' => [],
    'tests'    => [],
];
$__DD_PRINTED = false;

function __dd_emit(array $DD): void
{
    global $__DD_PRINTED;
    if ($__DD_PRINTED) {
        return;
    }
    $__DD_PRINTED = true;
    echo "\n@@DD_RESULT@@\n" . json_encode($DD, JSON_PARTIAL_OUTPUT_ON_ERROR);
}

function __dd_norm(string $s): string
{
    $s = str_replace("\r\n", "\n", $s);
    $lines = explode("\n", $s);
    foreach ($lines as $i => $l) {
        $lines[$i] = rtrim($l);
    }
    return trim(implode("\n", $lines));
}

function __dd_call(string $expr, ?Throwable &$err)
{
    $err = null;
    try {
        return eval('return ' . $expr . ';');
    } catch (Throwable $e) {
        $err = $e;
        return null;
    }
}

function __dd_show($v): string
{
    if ($v === null) {
        return 'null';
    }
    if (is_bool($v)) {
        return $v ? 'true' : 'false';
    }
    if (is_string($v)) {
        return $v;
    }
    $j = json_encode($v, JSON_PARTIAL_OUTPUT_ON_ERROR);
    return $j === false ? gettype($v) : $j;
}

register_shutdown_function(function () use (&$__DD) {
    global $__DD_PRINTED;
    if ($__DD_PRINTED) {
        return;
    }
    // We got here without printing a result: exit()/die() or a fatal error.
    $last = error_get_last();
    if ($last !== null && in_array($last['type'], [E_ERROR, E_PARSE, E_COMPILE_ERROR, E_CORE_ERROR], true)) {
        $__DD['error'] = [
            'class'   => 'FatalError',
            'message' => $last['message'],
            'line'    => $last['line'],
            'file'    => basename($last['file']),
        ];
    } elseif ($__DD['error'] === null) {
        $__DD['error'] = [
            'class'   => 'EarlyExit',
            'message' => 'The script stopped before the checks could run (exit or die?).',
            'line'    => 0,
            'file'    => 'player.php',
        ];
    }
    if (ob_get_level() > 0) {
        $out = ob_get_contents();
        if ($out !== false) {
            $__DD['output'] = $out;
        }
        @ob_end_clean();
    }
    $__DD['passed'] = false;
    __dd_emit($__DD);
});

$__dd_tests = json_decode((string) file_get_contents(__DIR__ . '/tests.json'), true);
if (!is_array($__dd_tests)) {
    $__dd_tests = [];
}

set_error_handler(function ($no, $str, $file, $line) use (&$__DD) {
    $__DD['warnings'][] = ['message' => $str, 'line' => $line];
    return true;
});

// ---- run the player's code -------------------------------------------------
ob_start();
$__dd_thrown = null;
try {
    include __DIR__ . '/player.php';
} catch (Throwable $__dd_e) {
    $__dd_thrown = $__dd_e;
}
$__DD['output'] = (string) ob_get_clean();

if ($__dd_thrown !== null) {
    $__DD['error'] = [
        'class'   => get_class($__dd_thrown),
        'message' => $__dd_thrown->getMessage(),
        'line'    => $__dd_thrown->getLine(),
        'file'    => basename($__dd_thrown->getFile()),
    ];
}

// ---- evaluate assertions ---------------------------------------------------
$__dd_all = true;
foreach ($__dd_tests as $__dd_t) {
    $type     = $__dd_t['type'] ?? 'output';
    $desc     = $__dd_t['desc'] ?? $type;
    $expected = $__dd_t['expected'] ?? null;
    $pass     = false;
    $actual   = null;
    $hadError = $__DD['error'] !== null;

    switch ($type) {
        case 'output':
            $actual = __dd_norm($__DD['output']);
            $pass   = !$hadError && $actual === __dd_norm((string) $expected);
            break;

        case 'output_contains':
            $actual = __dd_norm($__DD['output']);
            $pass   = !$hadError && str_contains($actual, (string) $expected);
            break;

        case 'output_not_contains':
            $actual = __dd_norm($__DD['output']);
            $pass   = !$hadError && !str_contains($actual, (string) $expected);
            break;

        case 'output_regex':
            $actual  = __dd_norm($__DD['output']);
            $pattern = (string) ($__dd_t['pattern'] ?? '//');
            $pass    = !$hadError && @preg_match($pattern, $actual) === 1;
            $expected = 'output matching ' . $pattern;
            break;

        case 'function':
            if ($hadError) {
                $actual = 'script error';
                break;
            }
            $err = null;
            $res = __dd_call((string) $__dd_t['call'], $err);
            if ($err !== null) {
                $actual = get_class($err) . ': ' . $err->getMessage();
            } else {
                $actual = __dd_show($res);
                $pass   = json_encode($res) === json_encode($expected);
            }
            $expected = __dd_show($expected);
            break;

        case 'throws':
            if ($hadError) {
                $actual = 'script error';
                break;
            }
            $err  = null;
            __dd_call((string) $__dd_t['call'], $err);
            $want = (string) ($__dd_t['exception'] ?? 'Throwable');
            $pass = $err !== null && $err instanceof $want;
            $actual   = $err === null ? 'no exception thrown' : get_class($err);
            $expected = 'an exception of type ' . $want;
            break;

        case 'var':
            $name = (string) ($__dd_t['name'] ?? '');
            if ($hadError) {
                $actual = 'script error';
                break;
            }
            if (!array_key_exists($name, $GLOBALS)) {
                $actual = "variable \$$name does not exist";
            } else {
                $actual = __dd_show($GLOBALS[$name]);
                $pass   = json_encode($GLOBALS[$name]) === json_encode($expected);
            }
            $expected = __dd_show($expected);
            break;

        case 'no_warnings':
            $pass     = !$hadError && count($__DD['warnings']) === 0;
            $actual   = count($__DD['warnings']) . ' warning(s)'
                      . ($__DD['warnings'] ? ' — first: ' . $__DD['warnings'][0]['message'] : '');
            $expected = 'no warnings';
            break;

        case 'no_error':
            $pass     = !$hadError;
            $actual   = $hadError ? $__DD['error']['class'] . ': ' . $__DD['error']['message'] : 'clean run';
            $expected = 'no errors';
            break;

        case 'code_contains':
            $src    = (string) file_get_contents(__DIR__ . '/player.php');
            $pass   = str_contains($src, (string) $expected);
            $actual = $pass ? 'found in code' : 'not found in code';
            $expected = 'code must contain: ' . $expected;
            break;

        case 'code_not_contains':
            $src    = (string) file_get_contents(__DIR__ . '/player.php');
            $pass   = !str_contains($src, (string) $expected);
            $actual = $pass ? 'not present (good)' : 'still present in code';
            $expected = 'code must NOT contain: ' . $expected;
            break;

        default:
            $actual   = "unknown test type '$type'";
            $expected = 'valid test type';
            break;
    }

    if (is_string($expected) === false) {
        $expected = __dd_show($expected);
    }
    if (is_string($actual) === false) {
        $actual = __dd_show($actual);
    }
    $__DD['tests'][] = ['desc' => $desc, 'pass' => $pass, 'expected' => $expected, 'actual' => $actual];
    if (!$pass) {
        $__dd_all = false;
    }
}

restore_error_handler();
$__DD['passed'] = $__dd_all && count($__dd_tests) > 0;
__dd_emit($__DD);
