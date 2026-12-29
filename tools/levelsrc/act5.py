"""ACT V — The Pro Summit. Zones 11-12: testing & modern PHP, patterns & finale."""

LEVELS = [
    # ═══════════════════ ZONE 11: THE TESTING GROUNDS ═══════════════════
    dict(
        zone=11, order=1, type="bug_hunt", title="The Honest Rig", monster="fatalis",
        goal="Fill in the spec's expected values, then make the rounder obey them: "
             "PASS rounds 2.7 up / PASS rounds 2.2 down",
        brief="Tests state what SHOULD happen before you trust what does. The spec "
              "says 0.5 rounds UP — but (int) casting TRUNCATES (2.7 becomes 2). "
              "First write the true expectations, watch them FAIL, then fix the "
              "function until they pass. That is test-driven thinking.",
        code='<?php\n'
             '// SPEC: round a price to whole coins (0.5 rounds up).\n'
             'function round_price(float $p): int {\n'
             '    return (int) $p;\n'
             '}\n'
             'function assert_equal($expected, $actual, $label) {\n'
             '    echo ($expected === $actual ? "PASS " : "FAIL ") . $label . "\\n";\n'
             '}\n'
             '// Fill in the expected values from the SPEC (not from the code!):\n'
             'assert_equal(0, round_price(2.7), "rounds 2.7 up");\n'
             'assert_equal(0, round_price(2.2), "rounds 2.2 down");\n',
        solution='<?php\n'
                 '// SPEC: round a price to whole coins (0.5 rounds up).\n'
                 'function round_price(float $p): int {\n'
                 '    return (int) round($p);\n'
                 '}\n'
                 'function assert_equal($expected, $actual, $label) {\n'
                 '    echo ($expected === $actual ? "PASS " : "FAIL ") . $label . "\\n";\n'
                 '}\n'
                 '// Fill in the expected values from the SPEC (not from the code!):\n'
                 'assert_equal(3, round_price(2.7), "rounds 2.7 up");\n'
                 'assert_equal(2, round_price(2.2), "rounds 2.2 down");\n',
        tests=[{"type": "output", "expected": "PASS rounds 2.7 up\nPASS rounds 2.2 down",
                "desc": "both spec assertions pass honestly"},
               {"type": "function", "call": "round_price(4.5)", "expected": 5,
                "desc": "4.5 rounds up to 5 (the spec, verified)"},
               {"type": "function", "call": "round_price(4.2)", "expected": 4,
                "desc": "4.2 rounds down to 4"}],
        hints=["Two jobs: the expected values (currently 0) are wrong AND the function truncates.",
               "Per the spec: 2.7 should become 3, 2.2 should become 2. Fix the expectations first, run, watch them fail.",
               "Then fix the function: return (int) round($p);"],
    ),
    dict(
        zone=11, order=2, type="bug_hunt", title="The Lazy River", monster="loopwyrm",
        goal="Generate the first four perfect squares lazily: 1 4 9 16",
        brief="A GENERATOR uses yield instead of return: it hands out one value, "
              "pauses, and resumes on the next request — an infinite river you sip "
              "from. return in a loop exits the whole function on the first pass; "
              "yield is what keeps it flowing.",
        code='<?php\n'
             'function squares() {\n'
             '    for ($i = 1; $i <= 4; $i++) {\n'
             '        return $i * $i;\n'
             '    }\n'
             '}\n'
             'foreach (squares() as $sq) {\n'
             '    echo $sq . " ";\n'
             '}\n',
        solution='<?php\n'
                 'function squares() {\n'
                 '    for ($i = 1; $i <= 4; $i++) {\n'
                 '        yield $i * $i;\n'
                 '    }\n'
                 '}\n'
                 'foreach (squares() as $sq) {\n'
                 '    echo $sq . " ";\n'
                 '}\n',
        tests=[{"type": "output", "expected": "1 4 9 16",
                "desc": "four squares flow from the river"},
               {"type": "code_contains", "expected": "yield",
                "desc": "the function is a true generator"},
               {"type": "no_warnings", "desc": "foreach receives an iterable"}],
        hints=["The foreach receives the number 1 — not something it can loop over.",
               "return exits immediately. Which keyword pauses and resumes instead?",
               "Replace return with yield."],
    ),
    dict(
        zone=11, order=3, type="bug_hunt", title="The Ranked Order", monster="fatalis",
        goal="Print the rank's inner value: Rank: master",
        brief="A backed enum (enum Rank: string) gives each case a value. The case "
              "itself (Rank::Master) is an OBJECT — to get the string inside, read "
              "->value. Enums replace loose 'magic strings' with named, typo-proof "
              "cases.",
        code='<?php\n'
             'enum Rank: string {\n'
             '    case Novice = "novice";\n'
             '    case Master = "master";\n'
             '}\n'
             'function title(Rank $r): string {\n'
             '    return "Rank: " . $r;\n'
             '}\n'
             'echo title(Rank::Master);\n',
        solution='<?php\n'
                 'enum Rank: string {\n'
                 '    case Novice = "novice";\n'
                 '    case Master = "master";\n'
                 '}\n'
                 'function title(Rank $r): string {\n'
                 '    return "Rank: " . $r->value;\n'
                 '}\n'
                 'echo title(Rank::Master);\n',
        tests=[{"type": "output", "expected": "Rank: master",
                "desc": "the enum's backing value is read"},
               {"type": "no_error", "desc": "no enum-to-string errors"}],
        hints=["Error: object of class Rank could not be converted to string.",
               "The enum case is an object carrying its string inside.",
               "Concatenate $r->value instead of $r."],
    ),
    dict(
        zone=11, order=4, type="bug_hunt", title="The Immutable Trophy", monster="fatalis",
        goal="The trophy keeps its true owner: Trophy belongs to Byte",
        brief="readonly properties can be written exactly ONCE (in the constructor) "
              "and never again — immutability enforced by the language. When someone "
              "tries to overwrite one, the fix is not to remove readonly; it is to "
              "remove the illegitimate write.",
        code='<?php\n'
             'class Trophy {\n'
             '    public function __construct(\n'
             '        public readonly string $owner\n'
             '    ) {}\n'
             '}\n'
             '$t = new Trophy("Byte");\n'
             '$t->owner = "Impostor";\n'
             'echo "Trophy belongs to " . $t->owner;\n',
        solution='<?php\n'
                 'class Trophy {\n'
                 '    public function __construct(\n'
                 '        public readonly string $owner\n'
                 '    ) {}\n'
                 '}\n'
                 '$t = new Trophy("Byte");\n'
                 'echo "Trophy belongs to " . $t->owner;\n',
        tests=[{"type": "output", "expected": "Trophy belongs to Byte",
                "desc": "the rightful owner remains"},
               {"type": "code_contains", "expected": "readonly",
                "desc": "the trophy stays immutable"},
               {"type": "no_error", "desc": "no illegal writes"}],
        hints=["Error: cannot modify readonly property. Who is trying to?",
               "readonly is doing its job — the impostor's line is the bug.",
               "Delete the $t->owner = \"Impostor\"; line."],
    ),
    dict(
        zone=11, order=5, type="bug_hunt", title="The Unfinished Dial", monster="fatalis",
        goal="A signal of 7 must read: high",
        brief="match throws an UnhandledMatchError when no arm fits — unlike switch, "
              "it never silently does nothing. That strictness is a gift: cover your "
              "cases, and add a default arm for everything else.",
        code='<?php\n'
             '$signal = 7;\n'
             '// 1-3: low   4-6: mid   7-9: high   else: unknown\n'
             '$band = match ($signal) {\n'
             '    1, 2, 3 => "low",\n'
             '    4, 5, 6 => "mid",\n'
             '};\n'
             'echo $band;\n',
        solution='<?php\n'
                 '$signal = 7;\n'
                 '// 1-3: low   4-6: mid   7-9: high   else: unknown\n'
                 '$band = match ($signal) {\n'
                 '    1, 2, 3 => "low",\n'
                 '    4, 5, 6 => "mid",\n'
                 '    7, 8, 9 => "high",\n'
                 '    default => "unknown",\n'
                 '};\n'
                 'echo $band;\n',
        tests=[{"type": "output", "expected": "high", "desc": "7 reads as high"},
               {"type": "code_contains", "expected": "default",
                "desc": "a default arm covers the unknown"},
               {"type": "no_error", "desc": "no UnhandledMatchError"}],
        hints=["UnhandledMatchError: 7 fits no arm on the dial.",
               "Add the missing 7, 8, 9 arm — and a default for everything else.",
               'Add: 7, 8, 9 => "high", and default => "unknown",'],
    ),
    dict(
        zone=11, order=6, type="oracle", title="The Null-Safe Scout", monster="nully",
        goal="Predict the scout report, both halves.",
        brief="?-> calls a method only if the left side is NOT null (otherwise the "
              "whole expression is null), and ?? supplies a fallback for null. "
              "strtoupper(...) with the (...) syntax turns a function into a "
              "first-class callable you can pass around.",
        code='<?php\n'
             'class Scout {\n'
             '    public ?Scout $next = null;\n'
             '    public function name(): string {\n'
             '        return "scout";\n'
             '    }\n'
             '}\n'
             '$a = new Scout();\n'
             'echo $a->next?->name() ?? "end of chain";\n'
             '$names = array_map(strtoupper(...), ["wind", "peak"]);\n'
             'echo " | " . implode(",", $names);\n',
        solution='<?php\n'
                 'class Scout {\n'
                 '    public ?Scout $next = null;\n'
                 '    public function name(): string {\n'
                 '        return "scout";\n'
                 '    }\n'
                 '}\n'
                 '$a = new Scout();\n'
                 'echo $a->next?->name() ?? "end of chain";\n'
                 '$names = array_map(strtoupper(...), ["wind", "peak"]);\n'
                 'echo " | " . implode(",", $names);\n',
        tests=[],
        choices=["end of chain | WIND,PEAK", "scout | WIND,PEAK",
                 "end of chain | wind,peak", "null | WIND,PEAK"],
        correct=0, hints=[],
    ),
    dict(
        zone=11, order=7, type="boss", title="BOSS: The Spec Gauntlet", monster="fatalis",
        xp=140, coins=60,
        goal="Make the whole embedded suite pass: PASS PASS PASS",
        brief="One line, three bugs: the slugifier must lowercase, turn spaces into "
              "DASHES, and trim outer whitespace first. The suite below the function "
              "is the judge — read the cases like a spec. When all three PASS, the "
              "gauntlet falls.",
        code='<?php\n'
             '// SPEC: lowercase; spaces become dashes; outer whitespace trimmed.\n'
             'function slugify(string $title): string {\n'
             '    return str_replace(" ", "_", $title);\n'
             '}\n'
             '\n'
             '$checks = [\n'
             '    ["Hello World", "hello-world"],\n'
             '    ["  Summit Trail  ", "summit-trail"],\n'
             '    ["PHP", "php"],\n'
             '];\n'
             'foreach ($checks as [$in, $want]) {\n'
             '    echo (slugify($in) === $want ? "PASS" : "FAIL") . " ";\n'
             '}\n',
        solution='<?php\n'
                 '// SPEC: lowercase; spaces become dashes; outer whitespace trimmed.\n'
                 'function slugify(string $title): string {\n'
                 '    return strtolower(str_replace(" ", "-", trim($title)));\n'
                 '}\n'
                 '\n'
                 '$checks = [\n'
                 '    ["Hello World", "hello-world"],\n'
                 '    ["  Summit Trail  ", "summit-trail"],\n'
                 '    ["PHP", "php"],\n'
                 '];\n'
                 'foreach ($checks as [$in, $want]) {\n'
                 '    echo (slugify($in) === $want ? "PASS" : "FAIL") . " ";\n'
                 '}\n',
        tests=[{"type": "output", "expected": "PASS PASS PASS",
                "desc": "the full suite passes"},
               {"type": "function", "call": 'slugify("Deep Code")',
                "expected": "deep-code",
                "desc": "slugify(\"Deep Code\") — no hardcoding the suite"},
               {"type": "function", "call": 'slugify("  A B  ")', "expected": "a-b",
                "desc": "trims before joining"}],
        hints=["Three transformations, three bugs: wrong separator, no lowercase, no trim.",
               "Work inside-out: trim first, then replace spaces with dashes, then lowercase.",
               'return strtolower(str_replace(" ", "-", trim($title)));'],
    ),

    # ═══════════════════ ZONE 12: SUMMIT OF PATTERNS ═══════════════════
    dict(
        zone=12, order=1, type="missing_rune", title="The Injected Bell", monster="parse_error_prime",
        goal="The tower must ring its injected bell: ding!",
        brief="Dependency Injection: instead of a class secretly building what it "
              "needs, its dependencies are HANDED IN through the constructor. The "
              "tower below already receives a Bell — it just forgets to keep it. "
              "Store the dependency, and the tower can ring anything you give it.",
        code='<?php\n'
             'class Bell {\n'
             '    public function ring(): string {\n'
             '        return "ding";\n'
             '    }\n'
             '}\n'
             'class Tower {\n'
             '    private $bell;\n'
             '    public function __construct(Bell $bell) {\n'
             '        // store the injected bell\n'
             '    }\n'
             '    public function alarm(): string {\n'
             '        return $this->bell->ring() . "!";\n'
             '    }\n'
             '}\n'
             '$tower = new Tower(new Bell());\n'
             'echo $tower->alarm();\n',
        solution='<?php\n'
                 'class Bell {\n'
                 '    public function ring(): string {\n'
                 '        return "ding";\n'
                 '    }\n'
                 '}\n'
                 'class Tower {\n'
                 '    private $bell;\n'
                 '    public function __construct(Bell $bell) {\n'
                 '        // store the injected bell\n'
                 '        $this->bell = $bell;\n'
                 '    }\n'
                 '    public function alarm(): string {\n'
                 '        return $this->bell->ring() . "!";\n'
                 '    }\n'
                 '}\n'
                 '$tower = new Tower(new Bell());\n'
                 'echo $tower->alarm();\n',
        tests=[{"type": "output", "expected": "ding!", "desc": "the injected bell rings"},
               {"type": "no_error", "desc": "no null-bell errors"}],
        hints=["Error: ring() on null — the bell arrived but was never kept.",
               "The constructor receives $bell and must store it on the object.",
               "Add $this->bell = $bell; inside the constructor."],
    ),
    dict(
        zone=12, order=2, type="missing_rune", title="The Potion Factory", monster="parse_error_prime",
        goal='The factory brews on demand: potion_factory("speed") makes feet blur.',
        brief="The FACTORY pattern: one function owns the messy 'which class do I "
              "build?' decision, and everyone else just asks for what they want by "
              "name. Unknown requests should fail loudly — throw a ValueError.",
        code='<?php\n'
             'interface Potion {\n'
             '    public function effect(): string;\n'
             '}\n'
             'class HealingPotion implements Potion {\n'
             '    public function effect(): string {\n'
             '        return "wounds close";\n'
             '    }\n'
             '}\n'
             'class SpeedPotion implements Potion {\n'
             '    public function effect(): string {\n'
             '        return "feet blur";\n'
             '    }\n'
             '}\n'
             'function potion_factory(string $kind): Potion {\n'
             '    // return the right potion for "healing" / "speed";\n'
             '    // throw new ValueError("Unknown potion") otherwise\n'
             '}\n'
             'echo potion_factory("speed")->effect();\n',
        solution='<?php\n'
                 'interface Potion {\n'
                 '    public function effect(): string;\n'
                 '}\n'
                 'class HealingPotion implements Potion {\n'
                 '    public function effect(): string {\n'
                 '        return "wounds close";\n'
                 '    }\n'
                 '}\n'
                 'class SpeedPotion implements Potion {\n'
                 '    public function effect(): string {\n'
                 '        return "feet blur";\n'
                 '    }\n'
                 '}\n'
                 'function potion_factory(string $kind): Potion {\n'
                 '    return match ($kind) {\n'
                 '        "healing" => new HealingPotion(),\n'
                 '        "speed" => new SpeedPotion(),\n'
                 '        default => throw new ValueError("Unknown potion"),\n'
                 '    };\n'
                 '}\n'
                 'echo potion_factory("speed")->effect();\n',
        tests=[{"type": "output", "expected": "feet blur",
                "desc": "the speed potion is brewed"},
               {"type": "function", "call": 'potion_factory("healing")->effect()',
                "expected": "wounds close", "desc": "the healing potion works too"},
               {"type": "throws", "call": 'potion_factory("mud")',
                "exception": "ValueError", "desc": "unknown brews are refused"}],
        hints=["The factory body is empty — decide by $kind which potion to new up.",
               "match ($kind) { ... } maps each name to a new object; default can throw.",
               'return match ($kind) { "healing" => new HealingPotion(), "speed" => new SpeedPotion(), default => throw new ValueError("Unknown potion") };'],
    ),
    dict(
        zone=12, order=3, type="bug_hunt", title="The Caravan's Route", monster="parse_error_prime",
        goal="The caravan must FLY: eagle flight to summit",
        brief="The STRATEGY pattern: behavior is a value you pass in, so changing "
              "HOW something works means swapping one argument — no class surgery. "
              "Both routes exist; the caravan was simply handed the slow one.",
        code='<?php\n'
             'class Caravan {\n'
             '    public function __construct(private $route) {}\n'
             '    public function travel(): string {\n'
             '        return ($this->route)("summit");\n'
             '    }\n'
             '}\n'
             '$safe = fn($dest) => "slow road to $dest";\n'
             '$fast = fn($dest) => "eagle flight to $dest";\n'
             '$c = new Caravan($safe);\n'
             'echo $c->travel();\n',
        solution='<?php\n'
                 'class Caravan {\n'
                 '    public function __construct(private $route) {}\n'
                 '    public function travel(): string {\n'
                 '        return ($this->route)("summit");\n'
                 '    }\n'
                 '}\n'
                 '$safe = fn($dest) => "slow road to $dest";\n'
                 '$fast = fn($dest) => "eagle flight to $dest";\n'
                 '$c = new Caravan($fast);\n'
                 'echo $c->travel();\n',
        tests=[{"type": "output", "expected": "eagle flight to summit",
                "desc": "the fast strategy is in use"}],
        hints=["Both strategies are defined. Which one gets handed to the caravan?",
               "The constructor call decides the behavior.",
               "Pass $fast instead of $safe: new Caravan($fast)"],
    ),
    dict(
        zone=12, order=4, type="missing_rune", title="The Watchful Beacon", monster="parse_error_prime",
        goal="When the beacon lights, all watchers react: village wakes gates close",
        brief="The OBSERVER pattern: the beacon keeps a list of watchers and "
              "notifies each when something happens. Subscribers attach; the "
              "publisher loops and calls. The attach method just needs to remember.",
        code='<?php\n'
             'class Beacon {\n'
             '    private array $watchers = [];\n'
             '    public function attach(callable $w): void {\n'
             '        // remember the watcher\n'
             '    }\n'
             '    public function light(): void {\n'
             '        foreach ($this->watchers as $w) {\n'
             '            $w();\n'
             '        }\n'
             '    }\n'
             '}\n'
             '$b = new Beacon();\n'
             '$b->attach(fn() => print("village wakes "));\n'
             '$b->attach(fn() => print("gates close "));\n'
             '$b->light();\n',
        solution='<?php\n'
                 'class Beacon {\n'
                 '    private array $watchers = [];\n'
                 '    public function attach(callable $w): void {\n'
                 '        // remember the watcher\n'
                 '        $this->watchers[] = $w;\n'
                 '    }\n'
                 '    public function light(): void {\n'
                 '        foreach ($this->watchers as $w) {\n'
                 '            $w();\n'
                 '        }\n'
                 '    }\n'
                 '}\n'
                 '$b = new Beacon();\n'
                 '$b->attach(fn() => print("village wakes "));\n'
                 '$b->attach(fn() => print("gates close "));\n'
                 '$b->light();\n',
        tests=[{"type": "output", "expected": "village wakes gates close",
                "desc": "every watcher reacts in order"}],
        hints=["The beacon lights... and nothing happens. attach() forgets everyone.",
               "Append each watcher to the $watchers array.",
               "Add $this->watchers[] = $w; inside attach()."],
    ),
    dict(
        zone=12, order=5, type="missing_rune", title="The Corridor Router", monster="parse_error_prime",
        goal='Route the request: dispatch to "/library" must reach the quiet stacks.',
        brief="A ROUTER is just an array from paths to handlers plus one lookup. "
              "Real frameworks (Laravel, Symfony) do exactly this with more polish: "
              "match the path, call the handler, 404 when nothing matches.",
        code='<?php\n'
             '$routes = [\n'
             '    "/"        => fn() => "home hall",\n'
             '    "/library" => fn() => "quiet stacks",\n'
             '];\n'
             'function dispatch(array $routes, string $path): string {\n'
             '    // call the matching handler;\n'
             '    // return "lost corridor" for unknown paths\n'
             '}\n'
             'echo dispatch($routes, "/library");\n',
        solution='<?php\n'
                 '$routes = [\n'
                 '    "/"        => fn() => "home hall",\n'
                 '    "/library" => fn() => "quiet stacks",\n'
                 '];\n'
                 'function dispatch(array $routes, string $path): string {\n'
                 '    // call the matching handler;\n'
                 '    // return "lost corridor" for unknown paths\n'
                 '    if (isset($routes[$path])) {\n'
                 '        return $routes[$path]();\n'
                 '    }\n'
                 '    return "lost corridor";\n'
                 '}\n'
                 'echo dispatch($routes, "/library");\n',
        tests=[{"type": "output", "expected": "quiet stacks",
                "desc": "the library route resolves"},
               {"type": "function",
                "call": 'dispatch(["/x" => fn() => "X marks it"], "/x")',
                "expected": "X marks it", "desc": "any route table works"},
               {"type": "function",
                "call": 'dispatch(["/" => fn() => "home"], "/nowhere")',
                "expected": "lost corridor", "desc": "unknown paths 404 gracefully"}],
        hints=["Look up $path in $routes; the value is a function to CALL.",
               "isset($routes[$path]) tells you if the route exists; $routes[$path]() calls it.",
               'if (isset($routes[$path])) { return $routes[$path](); } return "lost corridor";'],
    ),
    dict(
        zone=12, order=6, type="missing_rune", title="The Grand Assembly", monster="parse_error_prime",
        goal="Assemble Model-View-Controller: <h1>Byte — level 12</h1>",
        brief="MVC in one breath: the MODEL owns data, the VIEW renders it, the "
              "CONTROLLER connects the two — one line that fetches and hands over. "
              "Keeping the three separate is what keeps big apps sane.",
        code='<?php\n'
             '// MODEL\n'
             'function get_hero(): array {\n'
             '    return ["name" => "Byte", "level" => 12];\n'
             '}\n'
             '// VIEW\n'
             'function render(array $hero): string {\n'
             '    return "<h1>{$hero[\'name\']} — level {$hero[\'level\']}</h1>";\n'
             '}\n'
             '// CONTROLLER: fetch from the model, hand to the view.\n'
             'function hero_page(): string {\n'
             '}\n'
             'echo hero_page();\n',
        solution='<?php\n'
                 '// MODEL\n'
                 'function get_hero(): array {\n'
                 '    return ["name" => "Byte", "level" => 12];\n'
                 '}\n'
                 '// VIEW\n'
                 'function render(array $hero): string {\n'
                 '    return "<h1>{$hero[\'name\']} — level {$hero[\'level\']}</h1>";\n'
                 '}\n'
                 '// CONTROLLER: fetch from the model, hand to the view.\n'
                 'function hero_page(): string {\n'
                 '    return render(get_hero());\n'
                 '}\n'
                 'echo hero_page();\n',
        tests=[{"type": "output", "expected": "<h1>Byte — level 12</h1>",
                "desc": "the page renders through all three layers"},
               {"type": "function", "call": "hero_page()",
                "expected": "<h1>Byte — level 12</h1>",
                "desc": "the controller returns the rendered view"}],
        hints=["The controller is one line: model out, view in.",
               "get_hero() gives the data; render() wants the data.",
               "return render(get_hero());"],
    ),
    dict(
        zone=12, order=7, type="bug_hunt", title="The Legacy Ledger", monster="parse_error_prime",
        goal="Refactor the tax scroll: correct answers (55 220), no global state.",
        brief="Legacy code smell #1: the global keyword, welding a function to "
              "outside state. Refactor: make the rate a PARAMETER with a default. "
              "Smell #2: the formula forgot to divide by 100. Fix the math, cut the "
              "weld — same output shape, honest insides.",
        code='<?php\n'
             '$rate = 10;\n'
             'function tax($price) {\n'
             '    global $rate;\n'
             '    return $price + $price * $rate;\n'
             '}\n'
             'echo tax(50) . " " . tax(200);\n',
        solution='<?php\n'
                 'function tax($price, $rate = 10) {\n'
                 '    return $price + $price * $rate / 100;\n'
                 '}\n'
                 'echo tax(50) . " " . tax(200);\n',
        tests=[{"type": "output", "expected": "55 220",
                "desc": "both taxed prices are correct"},
               {"type": "code_not_contains", "expected": "global",
                "desc": "the global weld is cut"},
               {"type": "function", "call": "tax(100)", "expected": 110,
                "desc": "tax(100) is 110 — the formula generalizes"}],
        hints=["tax(50) gives 550 — the rate is applied as x10, not 10 percent.",
               "Divide by 100 in the formula. Then remove global by passing the rate in.",
               "function tax($price, $rate = 10) { return $price + $price * $rate / 100; }"],
    ),
    dict(
        zone=12, order=8, type="boss", title="FINAL BOSS: The Great Parse Error",
        monster="parse_error_prime", xp=200, coins=100,
        goal="Reboot Serverland. Five corruptions — expected output:\n"
             "Serverland reboot sequence / Citizens: 341 / ALERT: wrong gate code / "
             "lamp lamp lamp lamp lamp / Archive: sealed / "
             "Reboot complete. Hello, Serverland!",
        brief="This is the script that broke the world — five corruptions, one from "
              "each era of your journey: a syntax wound, a phantom variable, an "
              "assignment posing as a comparison, a loop that never ends, and an "
              "archive query wide open to injection (bind the request; a corrupted "
              "year matches nothing, and an empty archive prints 'sealed'). "
              "Fix them all. Reboot the world.",
        code='<?php\n'
             '// ======== SERVERLAND CORE BOOT SCRIPT ========\n'
             'echo "Serverland reboot sequence\\n"\n'
             '\n'
             '$population = 341;\n'
             'echo "Citizens: " . $poplation . "\\n";\n'
             '\n'
             '$gate_code = "3-theta";\n'
             'if ($gate_code = "9-omega") {\n'
             '    echo "Gates verified\\n";\n'
             '} else {\n'
             '    echo "ALERT: wrong gate code\\n";\n'
             '}\n'
             '\n'
             '$lit = 0;\n'
             'while ($lit < 5) {\n'
             '    echo "lamp ";\n'
             '}\n'
             '$lit++;\n'
             'echo "\\n";\n'
             '\n'
             '$db = new PDO("sqlite::memory:");\n'
             '$db->setAttribute(PDO::ATTR_ERRMODE, PDO::ERRMODE_EXCEPTION);\n'
             '$db->exec("CREATE TABLE archives (year INT, entry TEXT)");\n'
             '$db->exec("INSERT INTO archives VALUES (801, \'the founding\'),\n'
             '           (944, \'the great parse error\')");\n'
             '$wanted = "944\' OR year = \'801";\n'
             '$stmt = $db->query("SELECT entry FROM archives\n'
             '    WHERE year = \'$wanted\'");\n'
             '$entries = $stmt->fetchAll(PDO::FETCH_COLUMN);\n'
             'echo "Archive: " . implode(" & ", $entries) . "\\n";\n'
             'echo "Reboot complete. Hello, Serverland!";\n',
        solution='<?php\n'
                 '// ======== SERVERLAND CORE BOOT SCRIPT ========\n'
                 'echo "Serverland reboot sequence\\n";\n'
                 '\n'
                 '$population = 341;\n'
                 'echo "Citizens: " . $population . "\\n";\n'
                 '\n'
                 '$gate_code = "3-theta";\n'
                 'if ($gate_code == "9-omega") {\n'
                 '    echo "Gates verified\\n";\n'
                 '} else {\n'
                 '    echo "ALERT: wrong gate code\\n";\n'
                 '}\n'
                 '\n'
                 '$lit = 0;\n'
                 'while ($lit < 5) {\n'
                 '    echo "lamp ";\n'
                 '    $lit++;\n'
                 '}\n'
                 'echo "\\n";\n'
                 '\n'
                 '$db = new PDO("sqlite::memory:");\n'
                 '$db->setAttribute(PDO::ATTR_ERRMODE, PDO::ERRMODE_EXCEPTION);\n'
                 '$db->exec("CREATE TABLE archives (year INT, entry TEXT)");\n'
                 '$db->exec("INSERT INTO archives VALUES (801, \'the founding\'),\n'
                 '           (944, \'the great parse error\')");\n'
                 '$wanted = "944\' OR year = \'801";\n'
                 '$stmt = $db->prepare("SELECT entry FROM archives WHERE year = ?");\n'
                 '$stmt->execute([$wanted]);\n'
                 '$entries = $stmt->fetchAll(PDO::FETCH_COLUMN);\n'
                 'echo "Archive: " . ($entries ? implode(" & ", $entries) : "sealed")\n'
                 '    . "\\n";\n'
                 'echo "Reboot complete. Hello, Serverland!";\n',
        tests=[{"type": "output",
                "expected": "Serverland reboot sequence\nCitizens: 341\n"
                            "ALERT: wrong gate code\nlamp lamp lamp lamp lamp\n"
                            "Archive: sealed\nReboot complete. Hello, Serverland!",
                "desc": "the world reboots, line for line"},
               {"type": "code_contains", "expected": "prepare",
                "desc": "the archive query is prepared"},
               {"type": "no_warnings", "desc": "not one phantom remains"},
               {"type": "no_error", "desc": "a clean boot"}],
        hints=["Work top to bottom, one corruption at a time. First: a missing semicolon on the very first echo.",
               "Then: $poplation is a phantom; the gate uses = instead of ==; the lamp loop never increments ($lit++ sits OUTSIDE).",
               "Finally: prepare the archive query with a ? placeholder, execute([$wanted]), and print 'sealed' when no entries match: ($entries ? implode(\" & \", $entries) : \"sealed\")"],
    ),
]
