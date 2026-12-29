"""ACT IV — The Data Depths. Zones 8-10: namespaces, JSON/files/PDO, security."""

LEVELS = [
    # ═══════════════ ZONE 8: COMPOSER'S CONSERVATORY ═══════════════
    dict(
        zone=8, order=1, type="bug_hunt", title="The Misplayed Note", monster="deprecat",
        goal="The hall must ring: A perfect fifth rings out.",
        brief="A namespace is a family name for code: inside namespace Conservatory, "
              "the function tune() is really Conservatory\\tune(). A leading backslash "
              "\\tune() says 'the GLOBAL tune()' — which does not exist here. Inside a "
              "namespace, plain names resolve to the local namespace first.",
        code='<?php\n'
             'namespace Conservatory;\n'
             'function tune() {\n'
             '    return "A perfect fifth rings out.";\n'
             '}\n'
             'echo \\tune();\n',
        solution='<?php\n'
                 'namespace Conservatory;\n'
                 'function tune() {\n'
                 '    return "A perfect fifth rings out.";\n'
                 '}\n'
                 'echo tune();\n',
        tests=[{"type": "output", "expected": "A perfect fifth rings out.",
                "desc": "the tuning fork is found and struck"},
               {"type": "no_error", "desc": "no undefined-function errors"}],
        hints=["Undefined function tune() — yet it's defined six lines up. Look at the call.",
               "\\tune() means the GLOBAL tune. Yours lives in the Conservatory namespace.",
               "Remove the leading backslash: echo tune();"],
    ),
    dict(
        zone=8, order=2, type="bug_hunt", title="The Piano in Another Hall", monster="deprecat",
        goal="Play the piano from the Stage: plink",
        brief="Code in namespace Stage cannot see Hall\\Piano by its short name — "
              "PHP looks for Stage\\Piano and finds nothing. 'use Hall\\Piano;' "
              "imports the class so the short name works. This is exactly what those "
              "use-blocks at the top of real PHP files do.",
        code='<?php\n'
             'namespace Hall;\n'
             'class Piano {\n'
             '    public static function play() {\n'
             '        return "plink";\n'
             '    }\n'
             '}\n'
             '\n'
             'namespace Stage;\n'
             'echo Piano::play();\n',
        solution='<?php\n'
                 'namespace Hall;\n'
                 'class Piano {\n'
                 '    public static function play() {\n'
                 '        return "plink";\n'
                 '    }\n'
                 '}\n'
                 '\n'
                 'namespace Stage;\n'
                 'use Hall\\Piano;\n'
                 'echo Piano::play();\n',
        tests=[{"type": "output", "expected": "plink",
                "desc": "the piano sounds from the stage"},
               {"type": "no_error", "desc": "the class is found"}],
        hints=["Class \"Stage\\Piano\" not found — the piano lives in the Hall namespace.",
               "Import it into the Stage with a use statement.",
               "Add use Hall\\Piano; right after namespace Stage;"],
    ),
    dict(
        zone=8, order=3, type="missing_rune", title="The Instrument Summoner", monster="deprecat",
        goal="Summon a Violin that was never written down: it must hum.",
        brief="When PHP meets an unknown class, it asks the AUTOLOADER first: "
              "spl_autoload_register(fn) runs your function with the missing class "
              "name, giving you one chance to load it. Composer does exactly this — "
              "mapping names to files via PSR-4 — millions of times a day.",
        code='<?php\n'
             'class GenericInstrument {\n'
             '    public function sound() {\n'
             '        return "hum";\n'
             '    }\n'
             '}\n'
             '// Register an autoloader that aliases any missing class\n'
             '// to GenericInstrument:  class_alias("GenericInstrument", $class)\n'
             '\n'
             '$v = new Violin();\n'
             'echo $v->sound();\n',
        solution='<?php\n'
                 'class GenericInstrument {\n'
                 '    public function sound() {\n'
                 '        return "hum";\n'
                 '    }\n'
                 '}\n'
                 '// Register an autoloader that aliases any missing class\n'
                 '// to GenericInstrument:  class_alias("GenericInstrument", $class)\n'
                 'spl_autoload_register(function ($class) {\n'
                 '    class_alias("GenericInstrument", $class);\n'
                 '});\n'
                 '$v = new Violin();\n'
                 'echo $v->sound();\n',
        tests=[{"type": "output", "expected": "hum", "desc": "the summoned violin hums"},
               {"type": "code_contains", "expected": "spl_autoload_register",
                "desc": "an autoloader stands ready"},
               {"type": "no_error", "desc": "no class-not-found errors"}],
        hints=["Class \"Violin\" not found — nobody is listening for missing classes yet.",
               "spl_autoload_register(function ($class) { ... }); runs on every unknown class.",
               'Register: spl_autoload_register(function ($class) { class_alias("GenericInstrument", $class); });'],
    ),
    dict(
        zone=8, order=4, type="bug_hunt", title="The Aliased Catalogue", monster="deprecat",
        goal="Count the instruments through the alias: Instruments: 88",
        brief="use ... as Alias renames an import: use Library\\Catalogue as Cat "
              "makes Cat the ONLY short name for it here — the original short name "
              "Catalogue is not registered. Whichever name you import is the name "
              "you must call.",
        code='<?php\n'
             'namespace Library;\n'
             'class Catalogue {\n'
             '    public static function count() {\n'
             '        return 88;\n'
             '    }\n'
             '}\n'
             '\n'
             'namespace App;\n'
             'use Library\\Catalogue as Cat;\n'
             'echo "Instruments: " . Catalogue::count();\n',
        solution='<?php\n'
                 'namespace Library;\n'
                 'class Catalogue {\n'
                 '    public static function count() {\n'
                 '        return 88;\n'
                 '    }\n'
                 '}\n'
                 '\n'
                 'namespace App;\n'
                 'use Library\\Catalogue as Cat;\n'
                 'echo "Instruments: " . Cat::count();\n',
        tests=[{"type": "output", "expected": "Instruments: 88",
                "desc": "the catalogue is consulted via its alias"},
               {"type": "no_error", "desc": "the class resolves"}],
        hints=["App\\Catalogue not found — but you imported the class under a different name.",
               "The use statement gave the class the alias Cat.",
               "Call Cat::count() (or drop the alias from the use statement)."],
    ),
    dict(
        zone=8, order=5, type="boss", title="BOSS: The Silent Orchestra", monster="deprecat",
        xp=110, coins=45,
        goal="Both sections must sound: la-pa",
        brief="Functions can be imported too: use function Some\\Ns\\fn as name; "
              "The strings section is imported — the brass import was lost in the "
              "chaos. Restore it and the orchestra plays.",
        code='<?php\n'
             'namespace Music\\Strings;\n'
             'function note() {\n'
             '    return "la";\n'
             '}\n'
             '\n'
             'namespace Music\\Brass;\n'
             'function note() {\n'
             '    return "pa";\n'
             '}\n'
             '\n'
             'namespace Performance;\n'
             'use function Music\\Strings\\note as string_note;\n'
             '// the brass import vanished...\n'
             'echo string_note() . "-" . brass_note();\n',
        solution='<?php\n'
                 'namespace Music\\Strings;\n'
                 'function note() {\n'
                 '    return "la";\n'
                 '}\n'
                 '\n'
                 'namespace Music\\Brass;\n'
                 'function note() {\n'
                 '    return "pa";\n'
                 '}\n'
                 '\n'
                 'namespace Performance;\n'
                 'use function Music\\Strings\\note as string_note;\n'
                 'use function Music\\Brass\\note as brass_note;\n'
                 'echo string_note() . "-" . brass_note();\n',
        tests=[{"type": "output", "expected": "la-pa",
                "desc": "strings and brass in harmony"},
               {"type": "no_error", "desc": "every note resolves"}],
        hints=["brass_note() is undefined — compare how string_note() got its name.",
               "Mirror the existing use-function line for the Brass namespace.",
               "Add: use function Music\\Brass\\note as brass_note;"],
    ),

    # ═══════════════════ ZONE 9: THE DATA DEPTHS ═══════════════════
    dict(
        zone=9, order=1, type="bug_hunt", title="The Scroll of Depths", monster="corruptor",
        goal="Read the scroll: At 120m swims the anglerfish",
        brief="json_decode($json) returns an OBJECT (use ->depth); passing true as "
              "the second argument returns an ASSOCIATIVE ARRAY (use [\"depth\"]). "
              "Mixing the two access styles is a classic depth-charge.",
        code='<?php\n'
             '$scroll = \'{"depth": 120, "creature": "anglerfish"}\';\n'
             '$data = json_decode($scroll);\n'
             'echo "At " . $data["depth"] . "m swims the " . $data["creature"];\n',
        solution='<?php\n'
                 '$scroll = \'{"depth": 120, "creature": "anglerfish"}\';\n'
                 '$data = json_decode($scroll, true);\n'
                 'echo "At " . $data["depth"] . "m swims the " . $data["creature"];\n',
        tests=[{"type": "output", "expected": "At 120m swims the anglerfish",
                "desc": "the scroll is deciphered"},
               {"type": "no_error", "desc": "no object-as-array errors"}],
        hints=["Error: cannot use object of type stdClass as array.",
               "json_decode returns an object by default. You want an array — or -> access.",
               "Pass true as the second argument: json_decode($scroll, true)"],
    ),
    dict(
        zone=9, order=2, type="missing_rune", title="The Coral Report", monster="corruptor",
        goal='Pack the report into JSON, exactly: {"reef":"north","health":87}',
        brief="json_encode turns a PHP array into JSON text: associative keys become "
              "object fields. [\"reef\" => \"north\", \"health\" => 87] is all it "
              "takes — the encoder handles quotes, braces and commas.",
        code='<?php\n'
             '// Build the report array so the JSON matches the goal:\n'
             '$report = [];\n'
             'echo json_encode($report);\n',
        solution='<?php\n'
                 '// Build the report array so the JSON matches the goal:\n'
                 '$report = ["reef" => "north", "health" => 87];\n'
                 'echo json_encode($report);\n',
        tests=[{"type": "output", "expected": '{"reef":"north","health":87}',
                "desc": "the report is perfectly packed"}],
        hints=["Fill the array with two key => value pairs.",
               "Keys are strings; health is a NUMBER (no quotes on 87).",
               '$report = ["reef" => "north", "health" => 87];'],
    ),
    dict(
        zone=9, order=3, type="bug_hunt", title="The Reef's Memory", monster="corruptor",
        goal="Write, then read back: The reef remembers.",
        brief="file_put_contents(name, text) writes a file; file_get_contents(name) "
              "reads it back. The name must match EXACTLY — .txt and .text are "
              "different files, and reading a missing file is a warning plus false.",
        code='<?php\n'
             'file_put_contents("coral.txt", "The reef remembers.");\n'
             'echo file_get_contents("coral.text");\n',
        solution='<?php\n'
                 'file_put_contents("coral.txt", "The reef remembers.");\n'
                 'echo file_get_contents("coral.txt");\n',
        tests=[{"type": "output", "expected": "The reef remembers.",
                "desc": "the memory surfaces intact"},
               {"type": "no_warnings", "desc": "no failed-to-open warnings"}],
        hints=["Warning: failed to open stream. Compare the two filenames.",
               "You wrote coral.txt but tried to read coral.text.",
               "Make both names coral.txt."],
    ),
    dict(
        zone=9, order=4, type="bug_hunt", title="The Empty-Handed Diver", monster="corruptor",
        goal="An empty name must be challenged: Who goes there?",
        brief="Real requests arrive in superglobals like $_GET. NEVER trust them: "
              "values can be empty, missing or hostile. An empty string is falsy, so "
              "the if skips — but without an else, the code says NOTHING. Every "
              "input check needs a plan for the failing case.",
        code='<?php\n'
             '// Simulated request from the surface:\n'
             '$_GET = ["diver" => ""];\n'
             'if ($_GET["diver"]) {\n'
             '    echo "Welcome, " . $_GET["diver"];\n'
             '}\n',
        solution='<?php\n'
                 '// Simulated request from the surface:\n'
                 '$_GET = ["diver" => ""];\n'
                 'if ($_GET["diver"]) {\n'
                 '    echo "Welcome, " . $_GET["diver"];\n'
                 '} else {\n'
                 '    echo "Who goes there?";\n'
                 '}\n',
        tests=[{"type": "output", "expected": "Who goes there?",
                "desc": "the empty name is challenged"}],
        hints=["Run it: total silence. The if was false and there is no plan B.",
               "What should happen when the diver's name is empty?",
               'Add an else branch: echo "Who goes there?";'],
    ),
    dict(
        zone=9, order=5, type="bug_hunt", title="The Pearl Invitation", monster="corruptor",
        goal="kraken(at)deep.sea is no address — reply: That is not a real email address.",
        brief='filter_var($value, FILTER_VALIDATE_EMAIL) returns the email if valid, '
              'false if not — real validation in one call. Checking only "not empty" '
              'lets any nonsense through; validate the SHAPE of data, not its length.',
        code='<?php\n'
             '$address = "kraken(at)deep.sea";\n'
             'if ($address != "") {\n'
             '    echo "Invitation sent to $address";\n'
             '} else {\n'
             '    echo "That is not a real email address.";\n'
             '}\n',
        solution='<?php\n'
                 '$address = "kraken(at)deep.sea";\n'
                 'if (filter_var($address, FILTER_VALIDATE_EMAIL)) {\n'
                 '    echo "Invitation sent to $address";\n'
                 '} else {\n'
                 '    echo "That is not a real email address.";\n'
                 '}\n',
        tests=[{"type": "output", "expected": "That is not a real email address.",
                "desc": "the fake address is refused"},
               {"type": "code_contains", "expected": "FILTER_VALIDATE_EMAIL",
                "desc": "real validation is used"}],
        hints=["'Not empty' is not the same as 'is an email'. The kraken slipped through.",
               "PHP has a built-in validator for emails: filter_var with a specific filter.",
               "Use filter_var($address, FILTER_VALIDATE_EMAIL) as the condition."],
    ),
    dict(
        zone=9, order=6, type="bug_hunt", title="The Pearl Census", monster="corruptor",
        goal="Count the big pearls: Big pearls: 2",
        brief="PDO is PHP's universal database gateway. $db->query(sql) runs a SELECT "
              "and fetchColumn() grabs the first value of the first row. SQL errors "
              "name the missing table — read them as carefully as PHP errors. "
              "(This is a real SQLite database in memory!)",
        code='<?php\n'
             '$db = new PDO("sqlite::memory:");\n'
             '$db->setAttribute(PDO::ATTR_ERRMODE, PDO::ERRMODE_EXCEPTION);\n'
             '$db->exec("CREATE TABLE pearls (id INTEGER PRIMARY KEY, size INT)");\n'
             '$db->exec("INSERT INTO pearls (size) VALUES (7), (12), (5)");\n'
             '$stmt = $db->query("SELECT COUNT(*) FROM pearl WHERE size > 6");\n'
             'echo "Big pearls: " . $stmt->fetchColumn();\n',
        solution='<?php\n'
                 '$db = new PDO("sqlite::memory:");\n'
                 '$db->setAttribute(PDO::ATTR_ERRMODE, PDO::ERRMODE_EXCEPTION);\n'
                 '$db->exec("CREATE TABLE pearls (id INTEGER PRIMARY KEY, size INT)");\n'
                 '$db->exec("INSERT INTO pearls (size) VALUES (7), (12), (5)");\n'
                 '$stmt = $db->query("SELECT COUNT(*) FROM pearls WHERE size > 6");\n'
                 'echo "Big pearls: " . $stmt->fetchColumn();\n',
        tests=[{"type": "output", "expected": "Big pearls: 2",
                "desc": "the census counts 2 big pearls"},
               {"type": "no_error", "desc": "the query finds its table"}],
        hints=["PDOException: no such table. Compare the SELECT with the CREATE TABLE.",
               "The table was created as 'pearls' — plural.",
               "Fix the query: SELECT COUNT(*) FROM pearls WHERE size > 6"],
    ),
    dict(
        zone=9, order=7, type="bug_hunt", title="The Unbound Question", monster="corruptor",
        goal="Find the deep dwellers: viperfish, gulper",
        brief="A prepared statement has PLACEHOLDERS (:min) that execute() must fill: "
              "$stmt->execute([\"min\" => $min]). Preparing without binding is asking "
              "a question with a blank where the number goes.",
        code='<?php\n'
             '$db = new PDO("sqlite::memory:");\n'
             '$db->setAttribute(PDO::ATTR_ERRMODE, PDO::ERRMODE_EXCEPTION);\n'
             '$db->exec("CREATE TABLE fish (name TEXT, depth INT)");\n'
             '$db->exec("INSERT INTO fish VALUES (\'sunfish\', 20),\n'
             '           (\'viperfish\', 900), (\'gulper\', 1400)");\n'
             '$min = 500;\n'
             '$stmt = $db->prepare("SELECT name FROM fish WHERE depth >= :min");\n'
             '$stmt->execute();\n'
             'echo implode(", ", $stmt->fetchAll(PDO::FETCH_COLUMN));\n',
        solution='<?php\n'
                 '$db = new PDO("sqlite::memory:");\n'
                 '$db->setAttribute(PDO::ATTR_ERRMODE, PDO::ERRMODE_EXCEPTION);\n'
                 '$db->exec("CREATE TABLE fish (name TEXT, depth INT)");\n'
                 '$db->exec("INSERT INTO fish VALUES (\'sunfish\', 20),\n'
                 '           (\'viperfish\', 900), (\'gulper\', 1400)");\n'
                 '$min = 500;\n'
                 '$stmt = $db->prepare("SELECT name FROM fish WHERE depth >= :min");\n'
                 '$stmt->execute(["min" => $min]);\n'
                 'echo implode(", ", $stmt->fetchAll(PDO::FETCH_COLUMN));\n',
        tests=[{"type": "output", "expected": "viperfish, gulper",
                "desc": "only the deep dwellers surface"},
               {"type": "no_error", "desc": "the placeholder is bound"}],
        hints=["The statement has a :min placeholder that never received a value.",
               "execute() accepts an array of placeholder values.",
               '$stmt->execute(["min" => $min]);'],
    ),
    dict(
        zone=9, order=8, type="boss", title="BOSS: The Corruptor", monster="corruptor",
        xp=130, coins=55,
        goal="The fee ledger is destroyed, so the transfer MUST fail as a whole — "
             "balances untouched: Ola: 80, Rin: 20",
        brief="The Corruptor's favorite meal: a transfer that debits Ola, then dies "
              "before crediting anyone — money annihilated. A TRANSACTION makes steps "
              "all-or-nothing: beginTransaction(), then commit() on success, "
              "rollBack() in the catch. You cannot repair the fees table — make the "
              "failure SAFE instead.",
        code='<?php\n'
             '$db = new PDO("sqlite::memory:");\n'
             '$db->setAttribute(PDO::ATTR_ERRMODE, PDO::ERRMODE_EXCEPTION);\n'
             '$db->exec("CREATE TABLE accounts (name TEXT, shells INT)");\n'
             '$db->exec("INSERT INTO accounts VALUES (\'Ola\', 80), (\'Rin\', 20)");\n'
             '\n'
             '// Transfer 50 shells from Ola to Rin, logging a fee.\n'
             '// (The fees table was destroyed by the Corruptor!)\n'
             '$db->exec("UPDATE accounts SET shells = shells - 50\n'
             '           WHERE name = \'Ola\'");\n'
             '$db->exec("INSERT INTO fees (amount) VALUES (1)");\n'
             '$db->exec("UPDATE accounts SET shells = shells + 50\n'
             '           WHERE name = \'Rin\'");\n'
             '\n'
             '$rows = $db->query("SELECT name, shells FROM accounts")->fetchAll();\n'
             '$out = [];\n'
             'foreach ($rows as $r) {\n'
             '    $out[] = $r["name"] . ": " . $r["shells"];\n'
             '}\n'
             'echo implode(", ", $out);\n',
        solution='<?php\n'
                 '$db = new PDO("sqlite::memory:");\n'
                 '$db->setAttribute(PDO::ATTR_ERRMODE, PDO::ERRMODE_EXCEPTION);\n'
                 '$db->exec("CREATE TABLE accounts (name TEXT, shells INT)");\n'
                 '$db->exec("INSERT INTO accounts VALUES (\'Ola\', 80), (\'Rin\', 20)");\n'
                 '\n'
                 '// Transfer 50 shells from Ola to Rin, logging a fee.\n'
                 '// (The fees table was destroyed by the Corruptor!)\n'
                 'try {\n'
                 '    $db->beginTransaction();\n'
                 '    $db->exec("UPDATE accounts SET shells = shells - 50\n'
                 '               WHERE name = \'Ola\'");\n'
                 '    $db->exec("INSERT INTO fees (amount) VALUES (1)");\n'
                 '    $db->exec("UPDATE accounts SET shells = shells + 50\n'
                 '               WHERE name = \'Rin\'");\n'
                 '    $db->commit();\n'
                 '} catch (PDOException $e) {\n'
                 '    $db->rollBack();\n'
                 '}\n'
                 '\n'
                 '$rows = $db->query("SELECT name, shells FROM accounts")->fetchAll();\n'
                 '$out = [];\n'
                 'foreach ($rows as $r) {\n'
                 '    $out[] = $r["name"] . ": " . $r["shells"];\n'
                 '}\n'
                 'echo implode(", ", $out);\n',
        tests=[{"type": "output", "expected": "Ola: 80, Rin: 20",
                "desc": "the failed transfer changed NOTHING"},
               {"type": "code_contains", "expected": "beginTransaction",
                "desc": "a transaction guards the steps"},
               {"type": "code_contains", "expected": "rollBack",
                "desc": "failure rolls everything back"},
               {"type": "no_error", "desc": "the failure is handled, not fatal"}],
        hints=["Without protection, Ola loses 50 shells and the script dies at the fees table.",
               "Wrap the three steps: beginTransaction() before, commit() after, and a try/catch whose catch calls rollBack().",
               "try { $db->beginTransaction(); ...3 execs...; $db->commit(); } catch (PDOException $e) { $db->rollBack(); }"],
    ),

    # ═══════════════════ ZONE 10: FIREWALL FORTRESS ═══════════════════
    dict(
        zone=10, order=1, type="bug_hunt", title="The Whispered Password", monster="injektor",
        goal="The gate terminal must yield nothing to trickery: No secrets for you.",
        brief="Glueing user input into SQL lets attackers rewrite your query — "
              "' OR '1'='1 turns a name check into 'always true' and leaks every "
              "secret. Prepared statements send the QUERY and the DATA separately; "
              "the input can never become SQL. This is the single most important "
              "security habit in PHP.",
        code='<?php\n'
             '$db = new PDO("sqlite::memory:");\n'
             '$db->setAttribute(PDO::ATTR_ERRMODE, PDO::ERRMODE_EXCEPTION);\n'
             '$db->exec("CREATE TABLE guards (name TEXT, secret TEXT)");\n'
             '$db->exec("INSERT INTO guards VALUES (\'bram\', \'tunnel-9\'),\n'
             '           (\'lys\', \'gate-3\')");\n'
             '// A visitor typed this into the gate terminal:\n'
             '$input = "nobody\' OR \'1\'=\'1";\n'
             '$rows = $db->query("SELECT secret FROM guards\n'
             '    WHERE name = \'$input\'")->fetchAll(PDO::FETCH_COLUMN);\n'
             'echo $rows ? "LEAKED: " . implode(",", $rows) : "No secrets for you.";\n',
        solution='<?php\n'
                 '$db = new PDO("sqlite::memory:");\n'
                 '$db->setAttribute(PDO::ATTR_ERRMODE, PDO::ERRMODE_EXCEPTION);\n'
                 '$db->exec("CREATE TABLE guards (name TEXT, secret TEXT)");\n'
                 '$db->exec("INSERT INTO guards VALUES (\'bram\', \'tunnel-9\'),\n'
                 '           (\'lys\', \'gate-3\')");\n'
                 '// A visitor typed this into the gate terminal:\n'
                 '$input = "nobody\' OR \'1\'=\'1";\n'
                 '$stmt = $db->prepare("SELECT secret FROM guards WHERE name = ?");\n'
                 '$stmt->execute([$input]);\n'
                 '$rows = $stmt->fetchAll(PDO::FETCH_COLUMN);\n'
                 'echo $rows ? "LEAKED: " . implode(",", $rows) : "No secrets for you.";\n',
        tests=[{"type": "output", "expected": "No secrets for you.",
                "desc": "the injection bounces off"},
               {"type": "code_contains", "expected": "prepare",
                "desc": "a prepared statement guards the gate"},
               {"type": "code_not_contains", "expected": "'$input'",
                "desc": "input is never glued into the SQL"}],
        hints=["Run it — BOTH secrets leak. The visitor's quote mark rewrote your query.",
               "Prepare the query with a ? placeholder, then execute with the input as data.",
               '$stmt = $db->prepare("... WHERE name = ?"); $stmt->execute([$input]);'],
    ),
    dict(
        zone=10, order=2, type="bug_hunt", title="The Poisoned Guestbook", monster="injektor",
        goal="Show the comment as harmless text — the script tags must appear "
             "escaped, not executed.",
        brief="Echoing user text into HTML lets visitors inject <script> that runs in "
              "every OTHER visitor's browser — Cross-Site Scripting (XSS). "
              "htmlspecialchars() converts < > & \" into harmless entities. "
              "Escape on OUTPUT, every single time.",
        code='<?php\n'
             '$comment = "<script>steal()</script>Nice fortress!";\n'
             '// Render the guestbook entry SAFELY.\n'
             'echo "<p>" . $comment . "</p>";\n',
        solution='<?php\n'
                 '$comment = "<script>steal()</script>Nice fortress!";\n'
                 '// Render the guestbook entry SAFELY.\n'
                 'echo "<p>" . htmlspecialchars($comment) . "</p>";\n',
        tests=[{"type": "output_contains", "expected": "&lt;script&gt;",
                "desc": "the script tag is neutralized into text"},
               {"type": "output_not_contains", "expected": "<script>",
                "desc": "no live script tag survives"},
               {"type": "output_contains", "expected": "Nice fortress!",
                "desc": "the honest part of the comment remains"}],
        hints=["The <script> tag goes straight into the page — any visitor's browser would run it.",
               "PHP has a function that turns < into &lt; and friends.",
               "Wrap the comment: htmlspecialchars($comment)"],
    ),
    dict(
        zone=10, order=3, type="bug_hunt", title="The Naked Password", monster="injektor",
        goal="Store the password properly, verify it properly: Access granted",
        brief="NEVER store passwords in plain text — a single leak burns every user. "
              "password_hash($pw, PASSWORD_DEFAULT) produces a salted, slow hash; "
              "password_verify($attempt, $hash) checks attempts against it. "
              "You never need to (and never can) read the original back.",
        code='<?php\n'
             '$password = "correct-horse";\n'
             '// Store... in PLAIN TEXT?! The Injektor grins.\n'
             '$stored = $password;\n'
             '$ok = ($stored == "correct-horse");\n'
             'echo $ok ? "Access granted" : "Denied";\n',
        solution='<?php\n'
                 '$password = "correct-horse";\n'
                 '// Store... properly hashed.\n'
                 '$stored = password_hash($password, PASSWORD_DEFAULT);\n'
                 '$ok = password_verify("correct-horse", $stored);\n'
                 'echo $ok ? "Access granted" : "Denied";\n',
        tests=[{"type": "output", "expected": "Access granted",
                "desc": "the right password still opens the gate"},
               {"type": "code_contains", "expected": "password_hash",
                "desc": "the password is hashed at rest"},
               {"type": "code_contains", "expected": "password_verify",
                "desc": "verification uses the proper check"}],
        hints=["The vault stores the password readable by anyone who breaches it.",
               "Hash on store, verify on check — two built-in functions.",
               '$stored = password_hash($password, PASSWORD_DEFAULT); then password_verify("correct-horse", $stored)'],
    ),
    dict(
        zone=10, order=4, type="bug_hunt", title="The Tower Whitelist", monster="injektor",
        goal="Unknown tower names are intruders: Intruder!",
        brief="When input must be one of a KNOWN set, compare against a whitelist: "
              "in_array($input, $allowed, true). Trying to sanitize evil out of a "
              "string is a losing game — allowing only known-good values wins it.",
        code='<?php\n'
             '$_GET = ["tower" => "9; DROP TABLE walls"];\n'
             '$allowed = ["north", "south", "east", "west"];\n'
             '$tower = $_GET["tower"];\n'
             'echo "Opening tower: " . $tower;\n',
        solution='<?php\n'
                 '$_GET = ["tower" => "9; DROP TABLE walls"];\n'
                 '$allowed = ["north", "south", "east", "west"];\n'
                 '$tower = $_GET["tower"];\n'
                 'if (in_array($tower, $allowed, true)) {\n'
                 '    echo "Opening tower: " . $tower;\n'
                 '} else {\n'
                 '    echo "Intruder!";\n'
                 '}\n',
        tests=[{"type": "output", "expected": "Intruder!",
                "desc": "the hostile name is rejected"},
               {"type": "code_contains", "expected": "in_array",
                "desc": "a whitelist guards the towers"}],
        hints=["The tower name goes straight to the door mechanism — whatever it says.",
               "Check the input against $allowed before using it; reject everything else.",
               'if (in_array($tower, $allowed, true)) { ...open... } else { echo "Intruder!"; }'],
    ),
    dict(
        zone=10, order=5, type="bug_hunt", title="The Forged Seal", monster="injektor",
        goal="The forged token must be caught: Forged request blocked!",
        brief="A CSRF token proves a request really came from YOUR form: the session "
              "holds the true token, the request carries a copy, and they must match. "
              "Compare with hash_equals() — a timing-safe comparison that doesn't "
              "leak how much of the token matched.",
        code='<?php\n'
             '$_SESSION = ["csrf" => "tok_88f2"];\n'
             '$_POST = ["action" => "open_gate", "csrf" => "tok_FORGED"];\n'
             '// Only act when the request token matches the session token!\n'
             'echo "Gate action: " . $_POST["action"];\n',
        solution='<?php\n'
                 '$_SESSION = ["csrf" => "tok_88f2"];\n'
                 '$_POST = ["action" => "open_gate", "csrf" => "tok_FORGED"];\n'
                 '// Only act when the request token matches the session token!\n'
                 'if (hash_equals($_SESSION["csrf"], $_POST["csrf"])) {\n'
                 '    echo "Gate action: " . $_POST["action"];\n'
                 '} else {\n'
                 '    echo "Forged request blocked!";\n'
                 '}\n',
        tests=[{"type": "output", "expected": "Forged request blocked!",
                "desc": "the forgery is stopped at the seal"},
               {"type": "code_contains", "expected": "hash_equals",
                "desc": "tokens are compared timing-safely"}],
        hints=["The gate acts on ANY request — nobody checks the seal.",
               "Compare the session token with the posted token before acting.",
               'if (hash_equals($_SESSION["csrf"], $_POST["csrf"])) { act } else { echo "Forged request blocked!"; }'],
    ),
    dict(
        zone=10, order=6, type="oracle", title="The Escaping Mirror", monster="injektor",
        goal="Predict exactly how the mirror reflects this dangerous string.",
        brief="htmlspecialchars converts: < to &lt;   > to &gt;   & to &amp;   "
              "\" to &quot;. Letters, digits and most punctuation pass through "
              "unchanged.",
        code='<?php\n'
             '$s = "<b>5 & 6</b>";\n'
             'echo htmlspecialchars($s);\n',
        solution='<?php\n'
                 '$s = "<b>5 & 6</b>";\n'
                 'echo htmlspecialchars($s);\n',
        tests=[],
        choices=["&lt;b&gt;5 &amp; 6&lt;/b&gt;", "<b>5 & 6</b>",
                 "&lt;b&gt;5 & 6&lt;/b&gt;", "b5 &amp; 6b"],
        correct=0, hints=[],
    ),
    dict(
        zone=10, order=7, type="boss", title="BOSS: Injektor", monster="injektor",
        xp=140, coins=60,
        goal="Repel the combined assault: the output must contain 'Intrusion "
             "repelled' and no live script tag.",
        brief="Injektor attacks BOTH doors at once: an SQL injection in the login "
              "query AND an XSS payload waiting in the username echo. Fix the query "
              "with a prepared statement; the intruder falls into the safe branch, "
              "which already escapes. Two vulnerabilities, one clean fix.",
        code='<?php\n'
             '$db = new PDO("sqlite::memory:");\n'
             '$db->setAttribute(PDO::ATTR_ERRMODE, PDO::ERRMODE_EXCEPTION);\n'
             '$db->exec("CREATE TABLE users (name TEXT, pass TEXT)");\n'
             '$db->exec("INSERT INTO users VALUES (\'guard\', \'bastion\')");\n'
             '\n'
             '$_POST = [\n'
             '    "name" => "x\' OR \'a\'=\'a",\n'
             '    "pass" => "<script>open_gates()</script>",\n'
             '];\n'
             '$q = "SELECT COUNT(*) FROM users WHERE name = \'{$_POST[\'name\']}\'\n'
             '      AND pass = \'{$_POST[\'pass\']}\'";\n'
             '$ok = $db->query($q)->fetchColumn() > 0;\n'
             'if ($ok) {\n'
             '    echo "Welcome back, " . $_POST["name"];\n'
             '} else {\n'
             '    echo "Intrusion repelled: " . htmlspecialchars($_POST["name"]);\n'
             '}\n',
        solution='<?php\n'
                 '$db = new PDO("sqlite::memory:");\n'
                 '$db->setAttribute(PDO::ATTR_ERRMODE, PDO::ERRMODE_EXCEPTION);\n'
                 '$db->exec("CREATE TABLE users (name TEXT, pass TEXT)");\n'
                 '$db->exec("INSERT INTO users VALUES (\'guard\', \'bastion\')");\n'
                 '\n'
                 '$_POST = [\n'
                 '    "name" => "x\' OR \'a\'=\'a",\n'
                 '    "pass" => "<script>open_gates()</script>",\n'
                 '];\n'
                 '$stmt = $db->prepare(\n'
                 '    "SELECT COUNT(*) FROM users WHERE name = ? AND pass = ?");\n'
                 '$stmt->execute([$_POST["name"], $_POST["pass"]]);\n'
                 '$ok = $stmt->fetchColumn() > 0;\n'
                 'if ($ok) {\n'
                 '    echo "Welcome back, " . $_POST["name"];\n'
                 '} else {\n'
                 '    echo "Intrusion repelled: " . htmlspecialchars($_POST["name"]);\n'
                 '}\n',
        tests=[{"type": "output_contains", "expected": "Intrusion repelled",
                "desc": "the fake login is rejected"},
               {"type": "output_not_contains", "expected": "<script>",
                "desc": "no live script escapes"},
               {"type": "code_contains", "expected": "prepare",
                "desc": "the query is prepared, not glued"},
               {"type": "no_error", "desc": "the fortress stands"}],
        hints=["The OR 'a'='a' trick makes the count positive — the intruder walks in the front door.",
               "Rebuild the query as a prepared statement with two ? placeholders.",
               '$stmt = $db->prepare("...name = ? AND pass = ?"); $stmt->execute([$_POST["name"], $_POST["pass"]]);'],
    ),
]
