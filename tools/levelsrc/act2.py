"""ACT II — The Function Foundry. Zones 4-5: arrays, functions."""

LEVELS = [
    # ═══════════════════ ZONE 4: ARRAY ARCHIPELAGO ═══════════════════
    dict(
        zone=4, order=1, type="bug_hunt", title="The First Island", monster="off_by_wan",
        goal="The ferry's first stop must be: First stop: Sandbar",
        brief="An array is a row of boxes under one name. Boxes are numbered from ZERO: "
              "$islands[0] is the first island, [1] the second. Forgetting this is the "
              "single most common array bug in existence.",
        code='<?php\n'
             '$islands = ["Sandbar", "Palmrock", "Coral Cove"];\n'
             'echo "First stop: " . $islands[1];\n',
        solution='<?php\n'
                 '$islands = ["Sandbar", "Palmrock", "Coral Cove"];\n'
                 'echo "First stop: " . $islands[0];\n',
        tests=[{"type": "output", "expected": "First stop: Sandbar",
                "desc": "ferry stops at Sandbar first"}],
        hints=["The ferry went to Palmrock — the SECOND island. Why?",
               "Array boxes are numbered starting at 0.",
               "Use $islands[0] for the first island."],
    ),
    dict(
        zone=4, order=2, type="bug_hunt", title="The Cargo Manifest", monster="off_by_wan",
        goal="List all cargo, nothing more: rope lantern map",
        brief="count($arr) returns HOW MANY items an array has — but the last valid "
              "index is count-1. Looping with <= count walks one step off the pier. "
              "Off-By-Wan's favorite trick.",
        code='<?php\n'
             '$cargo = ["rope", "lantern", "map"];\n'
             'for ($i = 0; $i <= count($cargo); $i++) {\n'
             '    echo $cargo[$i] . " ";\n'
             '}\n',
        solution='<?php\n'
                 '$cargo = ["rope", "lantern", "map"];\n'
                 'for ($i = 0; $i < count($cargo); $i++) {\n'
                 '    echo $cargo[$i] . " ";\n'
                 '}\n',
        tests=[{"type": "output", "expected": "rope lantern map",
                "desc": "the manifest lists exactly the cargo"},
               {"type": "no_warnings", "desc": "nobody reaches for a box that isn't there"}],
        hints=["A warning: Undefined array key 3. But the array has keys 0, 1, 2...",
               "count($cargo) is 3, but the last box is number 2.",
               "Use < instead of <= in the loop condition."],
    ),
    dict(
        zone=4, order=3, type="bug_hunt", title="The Harbor Ledger", monster="nully",
        goal="The ledger must report: Ships in harbor: 4",
        brief='Associative arrays use NAMES as keys: ["ships" => 4]. Ask for a key that '
              'does not exist and PHP warns you and hands back null. Keys must match '
              'exactly — "ships", not "boats".',
        code='<?php\n'
             '$harbor = ["ships" => 4, "docks" => 2, "crates" => 90];\n'
             'echo "Ships in harbor: " . $harbor["boats"];\n',
        solution='<?php\n'
                 '$harbor = ["ships" => 4, "docks" => 2, "crates" => 90];\n'
                 'echo "Ships in harbor: " . $harbor["ships"];\n',
        tests=[{"type": "output", "expected": "Ships in harbor: 4",
                "desc": "ledger counts the ships"},
               {"type": "no_warnings", "desc": "no undefined-key warnings"}],
        hints=["The warning names the missing key. Which keys DOES the array have?",
               'The array knows "ships", "docks" and "crates" — not "boats".',
               'Change $harbor["boats"] to $harbor["ships"].'],
    ),
    dict(
        zone=4, order=4, type="missing_rune", title="The Treasure Chest", monster="shuffler",
        goal="The chest must hold three gems: ruby, pearl, opal",
        brief='$chest[] = "pearl"; appends one item to the end of an array — the empty '
              'brackets mean "next free slot". implode(", ", $arr) glues all items '
              'into one string with a separator.',
        code='<?php\n'
             '$chest = ["ruby"];\n'
             '// Add "pearl" and then "opal" to the chest (two lines):\n'
             '\n'
             'echo implode(", ", $chest);\n',
        solution='<?php\n'
                 '$chest = ["ruby"];\n'
                 '// Add "pearl" and then "opal" to the chest (two lines):\n'
                 '$chest[] = "pearl";\n'
                 '$chest[] = "opal";\n'
                 'echo implode(", ", $chest);\n',
        tests=[{"type": "output", "expected": "ruby, pearl, opal",
                "desc": "chest holds all three gems in order"}],
        hints=["You need to append two items to $chest.",
               '$chest[] = "something"; adds one item to the end.',
               'Add $chest[] = "pearl"; then $chest[] = "opal"; before the echo.'],
    ),
    dict(
        zone=4, order=5, type="bug_hunt", title="The Market Crier", monster="nully",
        goal="Announce every price: bread costs 3 coins. fish costs 7 coins.",
        brief="foreach ($arr as $key => $value) visits every pair in an associative "
              "array. With only ($arr as $value) you get just the VALUES — and using a "
              "value as if it were a key asks the array all the wrong questions.",
        code='<?php\n'
             '$prices = ["bread" => 3, "fish" => 7];\n'
             'foreach ($prices as $item) {\n'
             '    echo $item . " costs " . $prices[$item] . " coins. ";\n'
             '}\n',
        solution='<?php\n'
                 '$prices = ["bread" => 3, "fish" => 7];\n'
                 'foreach ($prices as $item => $price) {\n'
                 '    echo $item . " costs " . $price . " coins. ";\n'
                 '}\n',
        tests=[{"type": "output",
                "expected": "bread costs 3 coins. fish costs 7 coins.",
                "desc": "every ware is announced with its price"},
               {"type": "no_warnings", "desc": "no undefined-key warnings"}],
        hints=["Run it: $item holds 3 and 7 — the VALUES, not the names.",
               "foreach can hand you both: as $key => $value.",
               "Write foreach ($prices as $item => $price) and echo $price."],
    ),
    dict(
        zone=4, order=6, type="bug_hunt", title="The Rune Sorter", monster="shuffler",
        goal="The runes must line up alphabetically: alpha beta gamma",
        brief="sort($arr) sorts the array IN PLACE and returns only true/false. "
              "Assigning that return value back ($arr = sort($arr)) replaces your "
              "array with the boolean true — a classic. Call sort on its own line.",
        code='<?php\n'
             '$runes = ["gamma", "alpha", "beta"];\n'
             '$runes = sort($runes);\n'
             'echo implode(" ", $runes);\n',
        solution='<?php\n'
                 '$runes = ["gamma", "alpha", "beta"];\n'
                 'sort($runes);\n'
                 'echo implode(" ", $runes);\n',
        tests=[{"type": "output", "expected": "alpha beta gamma",
                "desc": "runes stand in alphabetical order"},
               {"type": "no_error", "desc": "no TypeError from a boolean array"}],
        hints=["TypeError: implode got a bool. Where did the array go?",
               "sort() returns true, not the sorted array. It sorts the original directly.",
               "Change line 3 to just: sort($runes);"],
    ),
    dict(
        zone=4, order=7, type="oracle", title="The Key Keeper", monster="shuffler",
        goal="Predict the Key Keeper's two answers.",
        brief="in_array(needle, haystack) answers true/false: is the value in there? "
              "array_search returns the KEY where it was found (or false). "
              "Remember: positions count from 0.",
        code='<?php\n'
             '$keys = ["iron", "silver", "gold"];\n'
             'var_dump(in_array("silver", $keys));\n'
             'echo array_search("gold", $keys);\n',
        solution='<?php\n'
                 '$keys = ["iron", "silver", "gold"];\n'
                 'var_dump(in_array("silver", $keys));\n'
                 'echo array_search("gold", $keys);\n',
        tests=[],
        choices=["bool(true)\n2", "bool(true)\n3", "bool(false)\n2", "silver\ngold"],
        correct=0, hints=[],
    ),
    dict(
        zone=4, order=8, type="bug_hunt", title="The Deep Map", monster="shuffler",
        goal="X marks the spot: The treasure lies at the rock",
        brief="Arrays can hold arrays. $map[1] is the second ROW (itself an array); "
              "$map[1][0] is that row's first cell. Echoing a whole array prints just "
              "'Array' and a warning — you must index all the way down to a value.",
        code='<?php\n'
             '$map = [\n'
             '    ["sand", "palm"],\n'
             '    ["rock", "cave"],\n'
             '];\n'
             'echo "The treasure lies at the " . $map[1];\n',
        solution='<?php\n'
                 '$map = [\n'
                 '    ["sand", "palm"],\n'
                 '    ["rock", "cave"],\n'
                 '];\n'
                 'echo "The treasure lies at the " . $map[1][0];\n',
        tests=[{"type": "output", "expected": "The treasure lies at the rock",
                "desc": "the treasure's true location"},
               {"type": "no_warnings", "desc": "no array-to-string conversion"}],
        hints=["The map printed the word 'Array'. $map[1] is a whole row, not one square.",
               "You need TWO indexes: row, then column.",
               "Use $map[1][0] — second row, first cell."],
    ),
    dict(
        zone=4, order=9, type="boss", title="BOSS: The Shuffler", monster="shuffler",
        xp=110, coins=45,
        goal="Restore the supply list: anchor, compass, rope, sail",
        brief="The Shuffler stuffed the list with junk and reversed your filter! "
              "array_filter KEEPS items where the callback returns true. The fn arrow "
              "function fn($s) => ... is a tiny one-line function. Keep everything "
              "that is NOT junk, sort it, join it.",
        code='<?php\n'
             '// 1) remove every "junk" entry\n'
             '// 2) sort alphabetically\n'
             '// 3) join with ", "\n'
             '$supplies = ["rope", "junk", "anchor", "junk", "sail", "compass"];\n'
             '$clean = array_filter($supplies, fn($s) => $s == "junk");\n'
             'sort($clean);\n'
             'echo implode(", ", $clean);\n',
        solution='<?php\n'
                 '// 1) remove every "junk" entry\n'
                 '// 2) sort alphabetically\n'
                 '// 3) join with ", "\n'
                 '$supplies = ["rope", "junk", "anchor", "junk", "sail", "compass"];\n'
                 '$clean = array_filter($supplies, fn($s) => $s != "junk");\n'
                 'sort($clean);\n'
                 'echo implode(", ", $clean);\n',
        tests=[{"type": "output", "expected": "anchor, compass, rope, sail",
                "desc": "supply list restored, junk gone"}],
        hints=["Run it — the 'clean' list is ALL junk. The filter keeps what matches...",
               "array_filter keeps items where the condition is TRUE. Yours is true for junk.",
               "Flip == to != in the filter callback."],
    ),

    # ═══════════════════ ZONE 5: THE FUNCTION FOUNDRY ═══════════════════
    dict(
        zone=5, order=1, type="bug_hunt", title="The Misnamed Spell", monster="typo_twins",
        goal="Summon the blade: A gleaming sword!",
        brief="function forge_sword() { ... } DEFINES a spell; forge_sword() CASTS it. "
              "The name at the call site must match the definition exactly — the Typo "
              "Twins live in the single missing letter.",
        code='<?php\n'
             'function forge_sword() {\n'
             '    return "A gleaming sword!";\n'
             '}\n'
             'echo forge_sord();\n',
        solution='<?php\n'
                 'function forge_sword() {\n'
                 '    return "A gleaming sword!";\n'
                 '}\n'
                 'echo forge_sword();\n',
        tests=[{"type": "output", "expected": "A gleaming sword!",
                "desc": "the sword is forged"},
               {"type": "no_error", "desc": "the spell's name is spoken correctly"}],
        hints=["Call to undefined function forge_sord() — but you defined one very like it.",
               "Compare the call on line 5 with the definition on line 2, letter by letter.",
               "The call is missing a w: it should be forge_sword()."],
    ),
    dict(
        zone=5, order=2, type="bug_hunt", title="The Hollow Anvil", monster="nully",
        goal="The anvil must yield its sum: Total: 7",
        brief="A function computes things in its own private workshop. Without a "
              "return statement, the result never leaves the workshop — the caller "
              "receives null. Calculating is not enough; you must hand the result back.",
        code='<?php\n'
             'function anvil_total($a, $b) {\n'
             '    $sum = $a + $b;\n'
             '}\n'
             '$t = anvil_total(3, 4);\n'
             'echo "Total: " . $t;\n',
        solution='<?php\n'
                 'function anvil_total($a, $b) {\n'
                 '    $sum = $a + $b;\n'
                 '    return $sum;\n'
                 '}\n'
                 '$t = anvil_total(3, 4);\n'
                 'echo "Total: " . $t;\n',
        tests=[{"type": "output", "expected": "Total: 7", "desc": "the sum emerges"},
               {"type": "function", "call": "anvil_total(3, 4)", "expected": 7,
                "desc": "anvil_total(3, 4) returns 7"},
               {"type": "function", "call": "anvil_total(10, -4)", "expected": 6,
                "desc": "anvil_total(10, -4) returns 6 (no hardcoding!)"}],
        hints=["The function computes $sum... and then does what with it?",
               "The caller receives nothing because the function never returns.",
               "Add return $sum; inside the function."],
    ),
    dict(
        zone=5, order=3, type="bug_hunt", title="The Half-Spoken Greeting", monster="fatalis",
        goal='greet("Byte") alone must work, defaulting the title to Apprentice: '
             'Hail, Apprentice Byte!',
        brief="Parameters can have DEFAULT values: function greet($name, "
              "$title = \"Apprentice\") makes $title optional. Without a default, "
              "calling with too few arguments is a fatal ArgumentCountError.",
        code='<?php\n'
             'function greet($name, $title) {\n'
             '    return "Hail, $title $name!";\n'
             '}\n'
             'echo greet("Byte");\n',
        solution='<?php\n'
                 'function greet($name, $title = "Apprentice") {\n'
                 '    return "Hail, $title $name!";\n'
                 '}\n'
                 'echo greet("Byte");\n',
        tests=[{"type": "output", "expected": "Hail, Apprentice Byte!",
                "desc": "one-argument greeting works"},
               {"type": "function", "call": 'greet("Ada", "Master")',
                "expected": "Hail, Master Ada!",
                "desc": "explicit titles still win"}],
        hints=["ArgumentCountError: the function demands two arguments, the call gives one.",
               "Make $title optional by giving it a default value in the signature.",
               'Change the signature to: function greet($name, $title = "Apprentice")'],
    ),
    dict(
        zone=5, order=4, type="bug_hunt", title="The Sealed Workshop", monster="nully",
        goal="Stoke the forge from 100 to 150: it must print 150",
        brief="Functions cannot see variables outside their own walls — that is SCOPE, "
              "and it is a feature. The clean fix is to PASS what the function needs "
              "as a parameter and return the result. (The global keyword exists, but "
              "it welds your code together — pass parameters instead.)",
        code='<?php\n'
             '$forge_heat = 100;\n'
             'function stoke() {\n'
             '    return $forge_heat + 50;\n'
             '}\n'
             'echo stoke();\n',
        solution='<?php\n'
                 '$forge_heat = 100;\n'
                 'function stoke($heat) {\n'
                 '    return $heat + 50;\n'
                 '}\n'
                 'echo stoke($forge_heat);\n',
        tests=[{"type": "output", "expected": "150", "desc": "the forge reaches 150"},
               {"type": "no_warnings", "desc": "no undefined-variable warnings inside"}],
        hints=["Inside stoke(), $forge_heat is undefined. Functions can't see outside variables.",
               "Hand the heat to the function through its parentheses.",
               "Give stoke a $heat parameter and call stoke($forge_heat)."],
    ),
    dict(
        zone=5, order=5, type="bug_hunt", title="The Strict Appraiser", monster="fatalis",
        goal="The appraiser must value the relic at exactly: 150",
        brief="Type declarations promise what goes in and out: function f(int $x): "
              "float. Break the promise and PHP throws a TypeError. Multiplying an int "
              "by 1.5 produces a FLOAT — the return type must say so.",
        code='<?php\n'
             'declare(strict_types=1);\n'
             'function appraise(int $price): int {\n'
             '    return $price * 1.5;\n'
             '}\n'
             'echo appraise(100);\n',
        solution='<?php\n'
                 'declare(strict_types=1);\n'
                 'function appraise(int $price): float {\n'
                 '    return $price * 1.5;\n'
                 '}\n'
                 'echo appraise(100);\n',
        tests=[{"type": "output", "expected": "150", "desc": "the relic is valued at 150"},
               {"type": "function", "call": "appraise(200)", "expected": 300.0,
                "desc": "appraise(200) returns 300 (no hardcoding)"},
               {"type": "no_error", "desc": "no TypeError under strict types"}],
        hints=["TypeError: the function promised to return int but produced a float.",
               "100 * 1.5 is 150.0 — a float. Which part of the signature lies?",
               "Change the return type from : int to : float."],
    ),
    dict(
        zone=5, order=6, type="bug_hunt", title="The Forgetful Enchanter", monster="nully",
        goal="Enchant 5 power with a bonus of 10: the amulet must print 15",
        brief="An anonymous function has its own scope too: to use an outside variable "
              "it must CAPTURE it with use ($var). (Arrow functions fn() => ... "
              "capture automatically — that's their superpower.)",
        code='<?php\n'
             '$bonus = 10;\n'
             '$enchant = function ($power) {\n'
             '    return $power + $bonus;\n'
             '};\n'
             'echo $enchant(5);\n',
        solution='<?php\n'
                 '$bonus = 10;\n'
                 '$enchant = function ($power) use ($bonus) {\n'
                 '    return $power + $bonus;\n'
                 '};\n'
                 'echo $enchant(5);\n',
        tests=[{"type": "output", "expected": "15", "desc": "the amulet holds 15 power"},
               {"type": "no_warnings", "desc": "the bonus is properly captured"}],
        hints=["Inside the closure, $bonus is undefined — closures don't see outside variables.",
               "Closures must explicitly capture: function ($x) use ($outside) { ... }",
               "Add use ($bonus) after the parameter list (or rewrite as fn($power) => $power + $bonus)."],
    ),
    dict(
        zone=5, order=7, type="oracle", title="The Assembly Line", monster="shuffler",
        goal="Predict what rolls off the ore-processing line.",
        brief="array_map transforms EVERY item through a function; array_filter keeps "
              "only the items that pass a test. Chained together they are an assembly "
              "line for data.",
        code='<?php\n'
             '$ores = [1, 2, 3, 4];\n'
             '$doubled = array_map(fn($n) => $n * 2, $ores);\n'
             '$big = array_filter($doubled, fn($n) => $n > 4);\n'
             'echo implode(",", $big);\n',
        solution='<?php\n'
                 '$ores = [1, 2, 3, 4];\n'
                 '$doubled = array_map(fn($n) => $n * 2, $ores);\n'
                 '$big = array_filter($doubled, fn($n) => $n > 4);\n'
                 'echo implode(",", $big);\n',
        tests=[],
        choices=["6,8", "2,4,6,8", "8", "3,4"],
        correct=0, hints=[],
    ),
    dict(
        zone=5, order=8, type="missing_rune", title="The Bottomless Scale", monster="fatalis",
        goal="One function must weigh ANY number of ingots: total_weight(3, 4, 5) is 12",
        brief="...$weights (the splat) collects every argument into one array — a "
              "VARIADIC function. array_sum adds an array up. Now one scale weighs "
              "any load, from nothing to a mountain.",
        code='<?php\n'
             '// Accept ANY number of ingot weights.\n'
             'function total_weight() {\n'
             '    return array_sum($weights);\n'
             '}\n'
             'echo total_weight(3, 4, 5);\n',
        solution='<?php\n'
                 '// Accept ANY number of ingot weights.\n'
                 'function total_weight(...$weights) {\n'
                 '    return array_sum($weights);\n'
                 '}\n'
                 'echo total_weight(3, 4, 5);\n',
        tests=[{"type": "output", "expected": "12", "desc": "three ingots weigh 12"},
               {"type": "function", "call": "total_weight(1, 2)", "expected": 3,
                "desc": "two ingots weigh 3"},
               {"type": "function", "call": "total_weight()", "expected": 0,
                "desc": "an empty scale weighs 0"}],
        hints=["$weights is undefined inside — the arguments never get collected.",
               "The splat operator ... gathers all arguments into an array.",
               "Change the signature to: function total_weight(...$weights)"],
    ),
    dict(
        zone=5, order=9, type="boss", title="BOSS: Fatalis", monster="fatalis",
        xp=120, coins=50,
        goal="Follow the Trace Rope to the true wound. The parcel must read: [FRAGILE!]",
        brief="Fatalis strikes deep in a call chain: deliver → package → stamp → "
              "engrave. The error ERUPTS at the top frame, but it was BORN where the "
              "wrong-shaped value was used. Read the chain bottom-up: engrave() treats "
              "its label as an array — but what is actually passed all the way down?",
        code='<?php\n'
             '// deliver() -> package() -> stamp() -> engrave()\n'
             'function engrave($label) {\n'
             '    return strtoupper($label["text"]);\n'
             '}\n'
             'function stamp($label) {\n'
             '    return engrave($label) . "!";\n'
             '}\n'
             'function package($label) {\n'
             '    return "[" . stamp($label) . "]";\n'
             '}\n'
             'function deliver() {\n'
             '    return package("fragile");\n'
             '}\n'
             'echo deliver();\n',
        solution='<?php\n'
                 '// deliver() -> package() -> stamp() -> engrave()\n'
                 'function engrave($label) {\n'
                 '    return strtoupper($label);\n'
                 '}\n'
                 'function stamp($label) {\n'
                 '    return engrave($label) . "!";\n'
                 '}\n'
                 'function package($label) {\n'
                 '    return "[" . stamp($label) . "]";\n'
                 '}\n'
                 'function deliver() {\n'
                 '    return package("fragile");\n'
                 '}\n'
                 'echo deliver();\n',
        tests=[{"type": "output", "expected": "[FRAGILE!]",
                "desc": "the parcel is stamped and delivered"},
               {"type": "function", "call": "deliver()", "expected": "[FRAGILE!]",
                "desc": "deliver() returns the finished parcel"},
               {"type": "no_error", "desc": "Fatalis is slain — clean run"},
               {"type": "no_warnings", "desc": "not even a scratch remains"}],
        hints=["The label travels: deliver passes \"fragile\" (a string) down the whole chain.",
               "engrave() does $label[\"text\"] — treating a plain string like an array.",
               "Fix engrave(): return strtoupper($label); — the label IS the text."],
    ),
]
