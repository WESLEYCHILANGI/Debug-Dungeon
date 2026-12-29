"""ACT I — The Shattered Village. Zones 1-3: echo/strings, variables, control flow."""

LEVELS = [
    # ═══════════════════════ ZONE 1: ECHO MEADOWS ═══════════════════════
    dict(
        zone=1, order=1, type="bug_hunt", title="The Silent Sign", monster="parsey",
        goal='The village sign must read: Welcome to Echo Meadows!',
        brief='PHP code lives between <?php tags. echo prints text. Text (a "string") '
              'must start and end with the SAME kind of quote: "double" or \'single\'. '
              'Mixing them confuses PHP completely.',
        code='<?php\n'
             '// The village sign should greet travellers.\n'
             'echo "Welcome to Echo Meadows!\';\n',
        solution='<?php\n'
                 '// The village sign should greet travellers.\n'
                 'echo "Welcome to Echo Meadows!";\n',
        tests=[{"type": "output", "expected": "Welcome to Echo Meadows!",
                "desc": "sign shows the greeting"}],
        hints=["Look very closely at the two quote marks around the text. Are they the same kind?",
               "The string starts with a double quote \" but ends with a single quote '.",
               "Change the final ' to \" so the string opens and closes with double quotes."],
    ),
    dict(
        zone=1, order=2, type="bug_hunt", title="The Baker's Board", monster="parsey",
        goal='The board must read: Bakery: fresh bread daily — open at dawn',
        brief='Every PHP statement ends with a semicolon ; — it is the full stop of code. '
              'Forget one, and PHP blames the NEXT line, because that is where it finally '
              'got confused. When an error names line N, always check line N-1 too.',
        code='<?php\n'
             'echo "Bakery: fresh bread daily"\n'
             'echo " — open at dawn";\n',
        solution='<?php\n'
                 'echo "Bakery: fresh bread daily";\n'
                 'echo " — open at dawn";\n',
        tests=[{"type": "output", "expected": "Bakery: fresh bread daily — open at dawn",
                "desc": "board shows the full message"}],
        hints=["The error mentions line 3, but the mistake was made just before that...",
               "How does every PHP statement have to end?",
               "Add a semicolon ; at the end of line 2."],
    ),
    dict(
        zone=1, order=3, type="oracle", title="The Whispering Well", monster="parsey",
        goal="Predict what the well whispers before the water settles.",
        brief='The dot . GLUES strings together (concatenation). It does not add numbers '
              'when both sides are strings — "5" . "3" is the text 5 glued to the text 3.',
        code='<?php\n'
             'echo "5" . "3";\n',
        solution='<?php\n'
                 'echo "5" . "3";\n',
        tests=[], choices=["53", "8", "5 . 3", "5 3"], correct=0,
        hints=[],
    ),
    dict(
        zone=1, order=4, type="bug_hunt", title="The Chatty Scarecrow", monster="parsey",
        goal='Only "The well is full." may be printed. The farmer\'s note must stay — as a comment.',
        brief='Lines starting with // are comments: notes for humans that PHP ignores. '
              'Without //, PHP tries to run your grocery list as code and panics.',
        code='<?php\n'
             'Remember to water the crops\n'
             'echo "The well is full.";\n',
        solution='<?php\n'
                 '// Remember to water the crops\n'
                 'echo "The well is full.";\n',
        tests=[{"type": "output", "expected": "The well is full.",
                "desc": "only the well report is printed"}],
        hints=["Line 2 is a note for the farmer, not PHP code. PHP still tries to run it.",
               "How do you mark a line as a comment so PHP skips it?",
               "Put // at the start of line 2."],
    ),
    dict(
        zone=1, order=5, type="bug_hunt", title="The Miller's Apostrophe", monster="parsey",
        goal="The mill banner must read: It's harvest day at the mill",
        brief="An apostrophe inside a single-quoted string ENDS the string early. Either "
              "escape it as \\' or wrap the whole string in double quotes instead.",
        code="<?php\n"
             "echo 'It's harvest day at the mill';\n",
        solution='<?php\n'
                 'echo "It\'s harvest day at the mill";\n',
        tests=[{"type": "output", "expected": "It's harvest day at the mill",
                "desc": "banner shows the apostrophe correctly"}],
        hints=["The apostrophe in It's looks exactly like the quote that opened the string...",
               "PHP thinks the string ends right after the word It.",
               "Wrap the whole text in \"double quotes\" (or escape the apostrophe as \\')."],
    ),
    dict(
        zone=1, order=6, type="missing_rune", title="The Mute Fountain", monster="nully",
        goal="Make the fountain say exactly: Hello, Serverland!",
        brief="Time to write your own line from scratch. echo, one string in quotes, "
              "one semicolon. That's a complete PHP statement.",
        code='<?php\n'
             '// The fountain\'s voice was erased. Write one line that prints:\n'
             '// Hello, Serverland!\n',
        solution='<?php\n'
                 '// The fountain\'s voice was erased. Write one line that prints:\n'
                 '// Hello, Serverland!\n'
                 'echo "Hello, Serverland!";\n',
        tests=[{"type": "output", "expected": "Hello, Serverland!",
                "desc": "fountain speaks the exact greeting"}],
        hints=["You need one statement: echo, then the text in quotes, then ;",
               'echo "some text here"; prints exactly that text.',
               'Write: echo "Hello, Serverland!"; on its own line.'],
    ),
    dict(
        zone=1, order=7, type="bug_hunt", title="The Two-Line Letter", monster="parsey",
        goal="The letter must print on TWO separate lines:\nline one\nline two",
        brief="Inside DOUBLE quotes, \\n becomes a real line break. Inside SINGLE quotes "
              "it stays as the two characters \\ and n. Single quotes are literal; "
              "double quotes are magical.",
        code="<?php\n"
             "echo 'line one\\nline two';\n",
        solution='<?php\n'
                 'echo "line one\\nline two";\n',
        tests=[{"type": "output", "expected": "line one\nline two",
                "desc": "letter has two real lines"}],
        hints=["Run it — the \\n is printed as text instead of starting a new line.",
               "Which kind of quotes turn \\n into an actual line break?",
               "Switch the single quotes to double quotes."],
    ),
    dict(
        zone=1, order=8, type="boss", title="BOSS: Parsey Prime", monster="parsey",
        xp=100, coins=40,
        goal="Restore the Village Crier! He must proclaim: "
             "Hear ye, hear ye! The market opens today. Bring your finest code!",
        brief="Parsey Prime carries THREE syntax wounds in one script. Fix one, run, and "
              "the next reveals itself. Semicolons, quote pairs — everything you have "
              "learned in Echo Meadows.",
        code='<?php\n'
             '// The Village Crier\'s proclamation — silenced by Parsey Prime!\n'
             'echo "Hear ye, hear ye! "\n'
             "echo 'The market opens today.;\n"
             'echo  Bring your finest code!";\n',
        solution='<?php\n'
                 '// The Village Crier\'s proclamation — silenced by Parsey Prime!\n'
                 'echo "Hear ye, hear ye! ";\n'
                 "echo 'The market opens today.';\n"
                 'echo " Bring your finest code!";\n',
        tests=[{"type": "output",
                "expected": "Hear ye, hear ye! The market opens today. Bring your finest code!",
                "desc": "the Crier's full proclamation rings out"}],
        hints=["There are three separate wounds. Fix the FIRST error PHP reports, run again, repeat.",
               "Line 3 is missing its semicolon. Line 4's string never closes. Line 5's string never opens.",
               "Line 3: add ; — Line 4: close with ' before the ; — Line 5: add \" before Bring."],
    ),

    # ═══════════════════════ ZONE 2: VARIABLE VALLEY ═══════════════════════
    dict(
        zone=2, order=1, type="bug_hunt", title="The Nameless Door", monster="nully",
        goal="The door must greet its owner: Welcome home, Byte!",
        brief="A variable is a named box: $name = \"Byte\"; stores Byte in the box $name. "
              "Variable names are case-sensitive and must be spelled EXACTLY the same "
              "everywhere — $name and $nmae are strangers.",
        code='<?php\n'
             '$name = "Byte";\n'
             'echo "Welcome home, " . $nmae . "!";\n',
        solution='<?php\n'
                 '$name = "Byte";\n'
                 'echo "Welcome home, " . $name . "!";\n',
        tests=[{"type": "output", "expected": "Welcome home, Byte!",
                "desc": "door greets Byte by name"},
               {"type": "no_warnings", "desc": "no undefined-variable whispers"}],
        hints=["The warning says a variable is undefined. But you DID define one on line 2...",
               "Compare the variable on line 2 with the one on line 3, letter by letter.",
               "$nmae is a typo — change it to $name."],
    ),
    dict(
        zone=2, order=2, type="bug_hunt", title="The Impatient Lantern", monster="nully",
        goal="The lantern must report: The lantern burns at 90%",
        brief="PHP reads top to bottom. You cannot use a variable BEFORE the line that "
              "gives it a value — at that moment the box does not exist yet.",
        code='<?php\n'
             'echo "The lantern burns at " . $brightness . "%";\n'
             '$brightness = 90;\n',
        solution='<?php\n'
                 '$brightness = 90;\n'
                 'echo "The lantern burns at " . $brightness . "%";\n',
        tests=[{"type": "output", "expected": "The lantern burns at 90%",
                "desc": "lantern reports 90%"},
               {"type": "no_warnings", "desc": "no undefined-variable whispers"}],
        hints=["On line 2, does $brightness exist yet?",
               "PHP runs line 2 before line 3. The value arrives too late.",
               "Swap the two lines: assign $brightness first, then echo."],
    ),
    dict(
        zone=2, order=3, type="bug_hunt", title="The Shopkeeper's Sum", monster="nully",
        goal="Three apples at 5 coins each. The till must show: Total: 15 coins",
        brief="Numbers do math; text does not. $quantity holds the WORD \"three\", and "
              "PHP cannot multiply by a word. Store numbers as plain digits without "
              "quotes: 3 is a number, \"three\" is a string.",
        code='<?php\n'
             '$price = 5;\n'
             '$quantity = "three";\n'
             '$total = $price * $quantity;\n'
             'echo "Total: " . $total . " coins";\n',
        solution='<?php\n'
                 '$price = 5;\n'
                 '$quantity = 3;\n'
                 '$total = $price * $quantity;\n'
                 'echo "Total: " . $total . " coins";\n',
        tests=[{"type": "output", "expected": "Total: 15 coins",
                "desc": "till shows the right total"},
               {"type": "no_error", "desc": "no TypeError at the till"}],
        hints=["Can PHP multiply 5 by the word \"three\"?",
               "The quantity must be a NUMBER, not text.",
               'Change "three" to 3 (no quotes).'],
    ),
    dict(
        zone=2, order=4, type="bug_hunt", title="The Unsung Hero", monster="nully",
        goal="The bard must sing: The hero Byte arrives!",
        brief="Double-quoted strings INTERPOLATE: \"$hero\" becomes the variable's value. "
              "Single quotes print $hero literally, dollar sign and all. Choose quotes "
              "deliberately.",
        code="<?php\n"
             '$hero = "Byte";\n'
             "echo 'The hero $hero arrives!';\n",
        solution='<?php\n'
                 '$hero = "Byte";\n'
                 'echo "The hero $hero arrives!";\n',
        tests=[{"type": "output", "expected": "The hero Byte arrives!",
                "desc": "the bard names the hero"}],
        hints=["Run it — the bard literally sings the words dollar-hero.",
               "Which quotes replace $hero with its value?",
               "Switch the song from single quotes to double quotes."],
    ),
    dict(
        zone=2, order=5, type="oracle", title="The Mirror of Types", monster="nully",
        goal="The mirror shows what == and === REALLY compare. Predict its reflection.",
        brief="== compares values after 'type juggling' (0 == \"0\" is true). "
              "=== also compares TYPES (0 === \"0\" is false: int vs string). "
              "Professionals reach for === by default.",
        code='<?php\n'
             'var_dump(0 == "0");\n'
             'var_dump(0 === "0");\n'
             'var_dump("1" == "01");\n',
        solution='<?php\n'
                 'var_dump(0 == "0");\n'
                 'var_dump(0 === "0");\n'
                 'var_dump("1" == "01");\n',
        tests=[],
        choices=["bool(true)\nbool(false)\nbool(true)",
                 "bool(true)\nbool(true)\nbool(true)",
                 "bool(false)\nbool(false)\nbool(false)",
                 "bool(true)\nbool(false)\nbool(false)"],
        correct=0, hints=[],
    ),
    dict(
        zone=2, order=6, type="bug_hunt", title="The Gullible Gate", monster="nully",
        goal='The password is wrong, so the gate must say: The gate stays shut.',
        brief="A single = ASSIGNS a value; == COMPARES values. Inside an if, writing "
              "$guess = \"...\" quietly replaces the guess and is always truthy — the "
              "oldest trap in programming. The gate believes everyone.",
        code='<?php\n'
             '$guess = "wrong-word";\n'
             'if ($guess = "open-sesame") {\n'
             '    echo "The gate swings open!";\n'
             '} else {\n'
             '    echo "The gate stays shut.";\n'
             '}\n',
        solution='<?php\n'
                 '$guess = "wrong-word";\n'
                 'if ($guess == "open-sesame") {\n'
                 '    echo "The gate swings open!";\n'
                 '} else {\n'
                 '    echo "The gate stays shut.";\n'
                 '}\n',
        tests=[{"type": "output", "expected": "The gate stays shut.",
                "desc": "wrong password is rejected"},
               {"type": "code_contains", "expected": "==",
                "desc": "the gate COMPARES instead of assigning"}],
        hints=["The guess is wrong-word, yet the gate opens. Look at the if condition.",
               "Count the equals signs on line 3. Assignment or comparison?",
               "Change = to == (or ===) in the condition."],
    ),
    dict(
        zone=2, order=7, type="bug_hunt", title="The Unmovable Milestone", monster="parsey",
        goal="The milestone must read: You are in Variable Valley",
        brief="A const is carved in stone: it gets a value ONCE and can never be "
              "reassigned. That is its whole point — trying to change it is an error.",
        code='<?php\n'
             'const VILLAGE = "Variable Valley";\n'
             'VILLAGE = "Somewhere Else";\n'
             'echo "You are in " . VILLAGE;\n',
        solution='<?php\n'
                 'const VILLAGE = "Variable Valley";\n'
                 'echo "You are in " . VILLAGE;\n',
        tests=[{"type": "output", "expected": "You are in Variable Valley",
                "desc": "milestone names the valley"}],
        hints=["Someone tried to move the milestone on line 3. Can constants be reassigned?",
               "Constants cannot be changed after they are defined.",
               "Delete line 3 entirely."],
    ),
    dict(
        zone=2, order=8, type="missing_rune", title="Dump Vision", monster="nully",
        goal="Reveal $mystery's true form. The pedestal must show: int(49)",
        brief="var_dump() is your Dump Vision: it reveals a value's TYPE and contents. "
              "Note the twist: \"42\" is a string, but + forces it into a number, so "
              "\"42\" + 7 becomes the integer 49. var_dump proves it.",
        code='<?php\n'
             '$mystery = "42" + 7;\n'
             '// Cast Dump Vision on $mystery (one line):\n',
        solution='<?php\n'
                 '$mystery = "42" + 7;\n'
                 '// Cast Dump Vision on $mystery (one line):\n'
                 'var_dump($mystery);\n',
        tests=[{"type": "output", "expected": "int(49)",
                "desc": "the mystery's true type is revealed"}],
        hints=["The spell is a function: it takes the variable in parentheses.",
               "var_dump(...) prints a value's type and contents.",
               "Write: var_dump($mystery);"],
    ),
    dict(
        zone=2, order=9, type="boss", title="BOSS: Nully", monster="nully",
        xp=100, coins=40,
        goal="Light all four pedestals: The four pedestals: flame, wave, stone, gust.",
        brief="Nully has drained one pedestal — a variable that is used but never "
              "assigned. Your Dump Vision (the warning in the terminal) names the "
              "missing one. The fourth pedestal's element word is gust.",
        code='<?php\n'
             '// Nully drained one of these pedestals...\n'
             '$fire  = "flame";\n'
             '$water = "wave";\n'
             '$earth = "stone";\n'
             'echo "The four pedestals: $fire, $water, $earth, $wind.";\n',
        solution='<?php\n'
                 '// Nully drained one of these pedestals...\n'
                 '$fire  = "flame";\n'
                 '$water = "wave";\n'
                 '$earth = "stone";\n'
                 '$wind  = "gust";\n'
                 'echo "The four pedestals: $fire, $water, $earth, $wind.";\n',
        tests=[{"type": "output",
                "expected": "The four pedestals: flame, wave, stone, gust.",
                "desc": "all four pedestals shine"},
               {"type": "no_warnings", "desc": "Nully is fully banished (no warnings)"}],
        hints=["Run the code — the warning tells you exactly which pedestal Nully drained.",
               "$wind is used in the echo but never given a value.",
               'Add $wind = "gust"; before the echo.'],
    ),

    # ═══════════════════ ZONE 3: FORK ROAD & LOOPWOOD ═══════════════════
    dict(
        zone=3, order=1, type="bug_hunt", title="The Dark Corridor", monster="off_by_wan",
        goal="Only 2 torches burn — the corridor must warn: Too dark — light more torches!",
        brief="if (condition) runs its block only when the condition is TRUE; otherwise "
              "the else block runs. The corridor is safe only with MORE than 3 torches. "
              "Read conditions out loud: 'if torches is greater than 3'.",
        code='<?php\n'
             '$torches = 2;\n'
             '// Safe only with MORE than 3 lit torches.\n'
             'if ($torches < 3) {\n'
             '    echo "Safe to pass.";\n'
             '} else {\n'
             '    echo "Too dark — light more torches!";\n'
             '}\n',
        solution='<?php\n'
                 '$torches = 2;\n'
                 '// Safe only with MORE than 3 lit torches.\n'
                 'if ($torches > 3) {\n'
                 '    echo "Safe to pass.";\n'
                 '} else {\n'
                 '    echo "Too dark — light more torches!";\n'
                 '}\n',
        tests=[{"type": "output", "expected": "Too dark — light more torches!",
                "desc": "corridor warns when torches are few"}],
        hints=["Read line 4 aloud: 'if torches is LESS than 3, it is safe'. Is that the rule?",
               "The comment says safe means MORE than 3.",
               "Flip < to > in the condition."],
    ),
    dict(
        zone=3, order=2, type="bug_hunt", title="The Ranked Duel", monster="off_by_wan",
        goal="A power of 95 must be judged: legendary",
        brief="if/elseif chains check conditions TOP TO BOTTOM and run only the FIRST "
              "match. If a broad condition (>= 70) comes before a narrow one (>= 90), "
              "the narrow one can never win. Order conditions narrow-to-broad.",
        code='<?php\n'
             '$power = 95;\n'
             '// 90+: legendary   70+: strong   otherwise: training\n'
             'if ($power >= 70) {\n'
             '    echo "strong";\n'
             '} elseif ($power >= 90) {\n'
             '    echo "legendary";\n'
             '} else {\n'
             '    echo "training";\n'
             '}\n',
        solution='<?php\n'
                 '$power = 95;\n'
                 '// 90+: legendary   70+: strong   otherwise: training\n'
                 'if ($power >= 90) {\n'
                 '    echo "legendary";\n'
                 '} elseif ($power >= 70) {\n'
                 '    echo "strong";\n'
                 '} else {\n'
                 '    echo "training";\n'
                 '}\n',
        tests=[{"type": "output", "expected": "legendary",
                "desc": "95 power earns the legendary rank"}],
        hints=["95 is >= 70, so the first branch wins... but 95 is also >= 90.",
               "The broad check swallows everything before the narrow check gets a turn.",
               "Swap the two conditions: check >= 90 first, then >= 70."],
    ),
    dict(
        zone=3, order=3, type="bug_hunt", title="The Falling-Through Door", monster="off_by_wan",
        goal="Choosing the north door must print ONLY: You enter the Loopwood.",
        brief="In a switch, each case runs until it meets a break — otherwise execution "
              "FALLS THROUGH into the next case. Missing breaks are a classic source of "
              "double-triggered doors.",
        code='<?php\n'
             '$door = "north";\n'
             'switch ($door) {\n'
             '    case "north":\n'
             '        echo "You enter the Loopwood. ";\n'
             '    case "south":\n'
             '        echo "You fall into the swamp. ";\n'
             '        break;\n'
             '    default:\n'
             '        echo "You stay put. ";\n'
             '}\n',
        solution='<?php\n'
                 '$door = "north";\n'
                 'switch ($door) {\n'
                 '    case "north":\n'
                 '        echo "You enter the Loopwood. ";\n'
                 '        break;\n'
                 '    case "south":\n'
                 '        echo "You fall into the swamp. ";\n'
                 '        break;\n'
                 '    default:\n'
                 '        echo "You stay put. ";\n'
                 '}\n',
        tests=[{"type": "output", "expected": "You enter the Loopwood.",
                "desc": "north door leads only to the Loopwood"}],
        hints=["You entered the north door... and ALSO fell into the swamp?",
               "What stops a switch case from sliding into the next one?",
               "Add break; at the end of the north case."],
    ),
    dict(
        zone=3, order=4, type="missing_rune", title="The Rune Matcher", monster="parsey",
        goal="A water rune must glow: wave",
        brief="match (PHP 8) picks a value by exact comparison: "
              "match ($x) { \"a\" => \"result\", ... }. Unlike switch it RETURNS a value "
              "and throws an UnhandledMatchError if nothing matches — so cover your cases.",
        code='<?php\n'
             '$rune = "water";\n'
             '$element = match ($rune) {\n'
             '    "fire" => "flame",\n'
             '    // add: water => wave, earth => stone\n'
             '};\n'
             'echo $element;\n',
        solution='<?php\n'
                 '$rune = "water";\n'
                 '$element = match ($rune) {\n'
                 '    "fire" => "flame",\n'
                 '    "water" => "wave",\n'
                 '    "earth" => "stone",\n'
                 '};\n'
                 'echo $element;\n',
        tests=[{"type": "output", "expected": "wave", "desc": "water rune glows as wave"},
               {"type": "no_error", "desc": "no UnhandledMatchError"}],
        hints=["Run it: match found no arm for \"water\" and threw an error.",
               'Each arm looks like: "water" => "wave",',
               'Add "water" => "wave", and "earth" => "stone", inside the match.'],
    ),
    dict(
        zone=3, order=5, type="bug_hunt", title="The Unending Bridge", monster="loopwyrm",
        goal="The bridge needs EXACTLY 7 planks, then: plank plank plank plank plank "
             "plank plank — done!",
        brief="A while loop repeats as long as its condition is true. Something inside "
              "the loop must CHANGE the condition, or it never ends — the dreaded "
              "infinite loop. $planks++ adds 1 to $planks.",
        code='<?php\n'
             '$planks = 0;\n'
             'while ($planks < 7) {\n'
             '    echo "plank ";\n'
             '}\n'
             'echo "— done!";\n',
        solution='<?php\n'
                 '$planks = 0;\n'
                 'while ($planks < 7) {\n'
                 '    echo "plank ";\n'
                 '    $planks++;\n'
                 '}\n'
                 'echo "— done!";\n',
        tests=[{"type": "output",
                "expected": "plank plank plank plank plank plank plank — done!",
                "desc": "exactly 7 planks, then done"}],
        hints=["The Loopwyrm trapped it! Does $planks ever change inside the loop?",
               "The condition $planks < 7 stays true forever because $planks stays 0.",
               "Add $planks++; inside the loop, after the echo."],
    ),
    dict(
        zone=3, order=6, type="bug_hunt", title="The Bell of Five", monster="off_by_wan",
        goal="Ring the bell EXACTLY five times: DONG DONG DONG DONG DONG",
        brief="for ($i = 1; $i <= 5; $i++) runs with i = 1,2,3,4,5 — five times. "
              "Starting at 0 with <= 5 gives SIX runs. Off-By-Wan lives in the gap "
              "between < and <=. Count your loop's first and last value on your fingers.",
        code='<?php\n'
             '// Ring the bell exactly 5 times.\n'
             'for ($i = 0; $i <= 5; $i++) {\n'
             '    echo "DONG ";\n'
             '}\n',
        solution='<?php\n'
                 '// Ring the bell exactly 5 times.\n'
                 'for ($i = 1; $i <= 5; $i++) {\n'
                 '    echo "DONG ";\n'
                 '}\n',
        tests=[{"type": "output", "expected": "DONG DONG DONG DONG DONG",
                "desc": "the bell rings exactly five times"}],
        hints=["Count the DONGs in the output. How many did you get?",
               "i runs 0,1,2,3,4,5 — that is six values.",
               "Start at $i = 1 (or use $i < 5)."],
    ),
    dict(
        zone=3, order=7, type="oracle", title="The Skipping Stones", monster="loopwyrm",
        goal="Trace the loop in your head: which stones does Byte land on?",
        brief="continue skips the REST of this iteration and jumps to the next one. "
              "break leaves the loop entirely. Trace loops one iteration at a time, "
              "with a finger on the current value of $i.",
        code='<?php\n'
             'for ($i = 1; $i <= 6; $i++) {\n'
             '    if ($i % 2 == 0) {\n'
             '        continue;\n'
             '    }\n'
             '    if ($i > 4) {\n'
             '        break;\n'
             '    }\n'
             '    echo $i . " ";\n'
             '}\n',
        solution='<?php\n'
                 'for ($i = 1; $i <= 6; $i++) {\n'
                 '    if ($i % 2 == 0) {\n'
                 '        continue;\n'
                 '    }\n'
                 '    if ($i > 4) {\n'
                 '        break;\n'
                 '    }\n'
                 '    echo $i . " ";\n'
                 '}\n',
        tests=[],
        choices=["1 3", "1 3 5", "1 2 3 4", "2 4 6"],
        correct=0, hints=[],
    ),
    dict(
        zone=3, order=8, type="bug_hunt", title="The Overeager Pump", monster="loopwyrm",
        goal="The tank is empty (fuel = 0), so the pump must print only: Tank empty.",
        brief="do-while runs its body ONCE before checking the condition — sometimes "
              "that is exactly wrong. A plain while checks FIRST and may run zero "
              "times. Choose the loop that matches reality.",
        code='<?php\n'
             '$fuel = 0;\n'
             '// The pump must not run at all when fuel is 0.\n'
             'do {\n'
             '    echo "pumping ";\n'
             '    $fuel--;\n'
             '} while ($fuel > 0);\n'
             'echo "Tank empty.";\n',
        solution='<?php\n'
                 '$fuel = 0;\n'
                 '// The pump must not run at all when fuel is 0.\n'
                 'while ($fuel > 0) {\n'
                 '    echo "pumping ";\n'
                 '    $fuel--;\n'
                 '}\n'
                 'echo "Tank empty.";\n',
        tests=[{"type": "output", "expected": "Tank empty.",
                "desc": "the pump never runs on an empty tank"}],
        hints=["The pump ran once even though fuel was 0. When does do-while check its condition?",
               "do-while always runs the body at least once. You need a loop that can run zero times.",
               "Rewrite it as a plain while ($fuel > 0) { ... } loop."],
    ),
    dict(
        zone=3, order=9, type="missing_rune", title="The Woven Net", monster="loopwyrm",
        goal="Weave a 3x3 net — three lines, each with three stars:\n***\n***\n***",
        brief="Loops can nest: an OUTER loop for rows, an INNER loop for what happens "
              "inside each row. The inner loop runs completely for every single pass "
              "of the outer one.",
        code='<?php\n'
             '// Weave three rows of three stars each.\n'
             'for ($row = 0; $row < 3; $row++) {\n'
             '    // inner loop: print *** one star at a time\n'
             '    echo "\\n";\n'
             '}\n',
        solution='<?php\n'
                 '// Weave three rows of three stars each.\n'
                 'for ($row = 0; $row < 3; $row++) {\n'
                 '    for ($col = 0; $col < 3; $col++) {\n'
                 '        echo "*";\n'
                 '    }\n'
                 '    echo "\\n";\n'
                 '}\n',
        tests=[{"type": "output", "expected": "***\n***\n***",
                "desc": "a perfect 3x3 net"}],
        hints=["You need a second for loop INSIDE the first, before the \\n.",
               'The inner loop prints echo "*"; three times.',
               'Add: for ($col = 0; $col < 3; $col++) { echo "*"; } inside the row loop.'],
    ),
    dict(
        zone=3, order=10, type="boss", title="BOSS: Loopwyrm", monster="loopwyrm",
        xp=110, coins=45,
        goal="Escape all three chambers. Expected trail: 1 2 3 3 2 1 steps: 5",
        brief="The Loopwyrm coils through three chambers, each with a loop that never "
              "ends. Chamber 1 forgets to count. Chamber 2 counts the wrong way. "
              "Chamber 3 confuses continue with break. Slay all three.",
        code='<?php\n'
             '// CHAMBER 1: count up 1 2 3\n'
             '$i = 1;\n'
             'while ($i <= 3) {\n'
             '    echo $i . " ";\n'
             '}\n'
             '// CHAMBER 2: count down 3 2 1\n'
             'for ($j = 3; $j >= 1; $j++) {\n'
             '    echo $j . " ";\n'
             '}\n'
             '// CHAMBER 3: walk exactly 5 steps, then STOP\n'
             '$steps = 0;\n'
             'while (true) {\n'
             '    $steps++;\n'
             '    if ($steps >= 5) {\n'
             '        continue;\n'
             '    }\n'
             '}\n'
             'echo "steps: " . $steps;\n',
        solution='<?php\n'
                 '// CHAMBER 1: count up 1 2 3\n'
                 '$i = 1;\n'
                 'while ($i <= 3) {\n'
                 '    echo $i . " ";\n'
                 '    $i++;\n'
                 '}\n'
                 '// CHAMBER 2: count down 3 2 1\n'
                 'for ($j = 3; $j >= 1; $j--) {\n'
                 '    echo $j . " ";\n'
                 '}\n'
                 '// CHAMBER 3: walk exactly 5 steps, then STOP\n'
                 '$steps = 0;\n'
                 'while (true) {\n'
                 '    $steps++;\n'
                 '    if ($steps >= 5) {\n'
                 '        break;\n'
                 '    }\n'
                 '}\n'
                 'echo "steps: " . $steps;\n',
        tests=[{"type": "output", "expected": "1 2 3 3 2 1 steps: 5",
                "desc": "all three chambers escaped"}],
        hints=["Fix the chambers one at a time. Chamber 1: does $i ever grow?",
               "Chamber 2: $j++ moves AWAY from 1. Which operator counts down?",
               "Chamber 3: continue restarts the loop — break escapes it. Add $i++; use $j--; swap continue for break."],
    ),
]
