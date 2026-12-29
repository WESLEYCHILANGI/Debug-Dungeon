"""ACT III — The Object Observatory. Zones 6-7: OOP, exceptions."""

LEVELS = [
    # ═══════════════════ ZONE 6: CLASS CITADEL ═══════════════════
    dict(
        zone=6, order=1, type="bug_hunt", title="The Mumbling Golem", monster="diamond_golem",
        goal="The golem must introduce itself: I am Clay",
        brief="A class is a blueprint; an object is one thing built from it. INSIDE a "
              "method, the object refers to its own properties as $this->name — plain "
              "$name would be a brand-new local variable, empty and unrelated.",
        code='<?php\n'
             'class Golem {\n'
             '    public $name = "Clay";\n'
             '    public function speak() {\n'
             '        return "I am " . $name;\n'
             '    }\n'
             '}\n'
             '$g = new Golem();\n'
             'echo $g->speak();\n',
        solution='<?php\n'
                 'class Golem {\n'
                 '    public $name = "Clay";\n'
                 '    public function speak() {\n'
                 '        return "I am " . $this->name;\n'
                 '    }\n'
                 '}\n'
                 '$g = new Golem();\n'
                 'echo $g->speak();\n',
        tests=[{"type": "output", "expected": "I am Clay",
                "desc": "the golem speaks its name"},
               {"type": "no_warnings", "desc": "no undefined-variable mumbles"}],
        hints=["Inside speak(), $name is undefined — but the class clearly has a name...",
               "How does a method refer to ITS OWN object's properties?",
               "Use $this->name instead of $name."],
    ),
    dict(
        zone=6, order=2, type="bug_hunt", title="The Unlit Lantern", monster="diamond_golem",
        goal="The lantern must glow: The lantern glows emerald",
        brief="__construct (two underscores!) is the special method PHP calls "
              "automatically at new Lantern(...). A method named plain 'construct' is "
              "just an ordinary method nobody calls — the object is built, but empty.",
        code='<?php\n'
             'class Lantern {\n'
             '    public $color = "";\n'
             '    public function construct($color) {\n'
             '        $this->color = $color;\n'
             '    }\n'
             '}\n'
             '$l = new Lantern("emerald");\n'
             'echo "The lantern glows " . $l->color;\n',
        solution='<?php\n'
                 'class Lantern {\n'
                 '    public $color = "";\n'
                 '    public function __construct($color) {\n'
                 '        $this->color = $color;\n'
                 '    }\n'
                 '}\n'
                 '$l = new Lantern("emerald");\n'
                 'echo "The lantern glows " . $l->color;\n',
        tests=[{"type": "output", "expected": "The lantern glows emerald",
                "desc": "the constructor lights the lantern"}],
        hints=["new Lantern(\"emerald\") ran, but the color never arrived. Which method should catch it?",
               "PHP only auto-calls a method with a very specific name when an object is created.",
               "Rename construct to __construct (two leading underscores)."],
    ),
    dict(
        zone=6, order=3, type="missing_rune", title="The Sealed Vault", monster="diamond_golem",
        goal="Report the vault's gold WITHOUT making it public: 250",
        brief="private properties are visible only inside their own class — that is "
              "encapsulation, and it protects the gold. The classy way in: a public "
              "GETTER method that returns the value. The wall stays; you add a window.",
        code='<?php\n'
             'class Vault {\n'
             '    private $gold = 250;\n'
             '    // add a public method coins() that returns the gold\n'
             '}\n'
             '$v = new Vault();\n'
             'echo $v->coins();\n',
        solution='<?php\n'
                 'class Vault {\n'
                 '    private $gold = 250;\n'
                 '    // add a public method coins() that returns the gold\n'
                 '    public function coins() {\n'
                 '        return $this->gold;\n'
                 '    }\n'
                 '}\n'
                 '$v = new Vault();\n'
                 'echo $v->coins();\n',
        tests=[{"type": "output", "expected": "250", "desc": "the vault reports its gold"},
               {"type": "code_contains", "expected": "private",
                "desc": "the gold stays private"},
               {"type": "no_error", "desc": "no access violations"}],
        hints=["The vault needs a public method named coins() inside the class body.",
               "A getter is: public function coins() { return $this->gold; }",
               "Add that method inside the class — do NOT change private to public."],
    ),
    dict(
        zone=6, order=4, type="bug_hunt", title="The Shared Flame", monster="diamond_golem",
        goal="Light the forge once more — the flame count must reach: 4",
        brief="static properties and methods belong to the CLASS itself, not to any "
              "object — perfect for a count all forges share. A method that touches "
              "self::$flames and is called as Forge::light() must itself be declared "
              "static.",
        code='<?php\n'
             'class Forge {\n'
             '    public static $flames = 3;\n'
             '    public function light() {\n'
             '        self::$flames++;\n'
             '    }\n'
             '}\n'
             'Forge::light();\n'
             'echo Forge::$flames;\n',
        solution='<?php\n'
                 'class Forge {\n'
                 '    public static $flames = 3;\n'
                 '    public static function light() {\n'
                 '        self::$flames++;\n'
                 '    }\n'
                 '}\n'
                 'Forge::light();\n'
                 'echo Forge::$flames;\n',
        tests=[{"type": "output", "expected": "4", "desc": "the shared flame grows to 4"},
               {"type": "no_error", "desc": "no static-call errors"}],
        hints=["Error: calling a non-static method statically. Look at how light() is called.",
               "Forge::light() is a CLASS call — the method must be declared static.",
               "Add static: public static function light() { ... }"],
    ),
    dict(
        zone=6, order=5, type="bug_hunt", title="The Orphaned Golem", monster="diamond_golem",
        goal="Rocky must inherit his voice: Rocky says: Something stirs...",
        brief="extends makes a class INHERIT everything its parent has. StoneGolem "
              "without 'extends Creature' is an orphan — it never receives greet(). "
              "Fix the family tree and every golem built from it heals at once.",
        code='<?php\n'
             'class Creature {\n'
             '    public function greet() {\n'
             '        return "Something stirs...";\n'
             '    }\n'
             '}\n'
             'class StoneGolem {\n'
             '    public function name() {\n'
             '        return "Rocky";\n'
             '    }\n'
             '}\n'
             '$g = new StoneGolem();\n'
             'echo $g->name() . " says: " . $g->greet();\n',
        solution='<?php\n'
                 'class Creature {\n'
                 '    public function greet() {\n'
                 '        return "Something stirs...";\n'
                 '    }\n'
                 '}\n'
                 'class StoneGolem extends Creature {\n'
                 '    public function name() {\n'
                 '        return "Rocky";\n'
                 '    }\n'
                 '}\n'
                 '$g = new StoneGolem();\n'
                 'echo $g->name() . " says: " . $g->greet();\n',
        tests=[{"type": "output", "expected": "Rocky says: Something stirs...",
                "desc": "Rocky inherits the family voice"},
               {"type": "no_error", "desc": "no undefined-method errors"}],
        hints=["StoneGolem has no greet() method... but Creature does.",
               "How does one class inherit another's methods?",
               "Declare: class StoneGolem extends Creature"],
    ),
    dict(
        zone=6, order=6, type="missing_rune", title="The Broken Contract", monster="diamond_golem",
        goal="Honor the Repairable contract. The bridge must say: The bridge mends itself!",
        brief="An interface is a signed CONTRACT: any class that implements it MUST "
              "provide every listed method, with matching signatures. Break the "
              "contract and PHP refuses to even load the class.",
        code='<?php\n'
             'interface Repairable {\n'
             '    public function repair(): string;\n'
             '}\n'
             'class Bridge implements Repairable {\n'
             '    // the contract demands a repair() method...\n'
             '}\n'
             '$b = new Bridge();\n'
             'echo $b->repair();\n',
        solution='<?php\n'
                 'interface Repairable {\n'
                 '    public function repair(): string;\n'
                 '}\n'
                 'class Bridge implements Repairable {\n'
                 '    // the contract demands a repair() method...\n'
                 '    public function repair(): string {\n'
                 '        return "The bridge mends itself!";\n'
                 '    }\n'
                 '}\n'
                 '$b = new Bridge();\n'
                 'echo $b->repair();\n',
        tests=[{"type": "output", "expected": "The bridge mends itself!",
                "desc": "the contract is honored"},
               {"type": "no_error", "desc": "the class loads cleanly"}],
        hints=["Fatal error: Bridge must implement repair(). The interface is a promise.",
               "Write the method with the EXACT signature the interface declares.",
               'Add: public function repair(): string { return "The bridge mends itself!"; }'],
    ),
    dict(
        zone=6, order=7, type="oracle", title="The Echoing Hall", monster="diamond_golem",
        goal="A FireSpell is cast in the hall. Predict its full incantation.",
        brief="A child class can OVERRIDE a parent method — and still invoke the "
              "original with parent::method(). Trace the call: which cast() runs "
              "first, and what does it call?",
        code='<?php\n'
             'class Spell {\n'
             '    public function cast() {\n'
             '        return "spark";\n'
             '    }\n'
             '}\n'
             'class FireSpell extends Spell {\n'
             '    public function cast() {\n'
             '        return "flame " . parent::cast();\n'
             '    }\n'
             '}\n'
             '$s = new FireSpell();\n'
             'echo $s->cast();\n',
        solution='<?php\n'
                 'class Spell {\n'
                 '    public function cast() {\n'
                 '        return "spark";\n'
                 '    }\n'
                 '}\n'
                 'class FireSpell extends Spell {\n'
                 '    public function cast() {\n'
                 '        return "flame " . parent::cast();\n'
                 '    }\n'
                 '}\n'
                 '$s = new FireSpell();\n'
                 'echo $s->cast();\n',
        tests=[],
        choices=["flame spark", "spark", "flame", "spark flame"],
        correct=0, hints=[],
    ),
    dict(
        zone=6, order=8, type="bug_hunt", title="The Dim Crystal", monster="diamond_golem",
        goal="The crystal must shine: The crystal emits a soft light",
        brief="A trait is a reusable bundle of methods any class can absorb with "
              "'use TraitName;' — horizontal inheritance for shared behavior. "
              "Declaring the trait is not enough; the class must actually use it.",
        code='<?php\n'
             'trait Glows {\n'
             '    public function aura() {\n'
             '        return "soft light";\n'
             '    }\n'
             '}\n'
             'class Crystal {\n'
             '}\n'
             '$c = new Crystal();\n'
             'echo "The crystal emits a " . $c->aura();\n',
        solution='<?php\n'
                 'trait Glows {\n'
                 '    public function aura() {\n'
                 '        return "soft light";\n'
                 '    }\n'
                 '}\n'
                 'class Crystal {\n'
                 '    use Glows;\n'
                 '}\n'
                 '$c = new Crystal();\n'
                 'echo "The crystal emits a " . $c->aura();\n',
        tests=[{"type": "output", "expected": "The crystal emits a soft light",
                "desc": "the trait's glow is absorbed"},
               {"type": "no_error", "desc": "aura() exists on the crystal"}],
        hints=["Crystal has no aura() method — but the Glows trait offers one.",
               "A class absorbs a trait with a one-line statement in its body.",
               "Add use Glows; inside class Crystal { }."],
    ),
    dict(
        zone=6, order=9, type="boss", title="BOSS: The Diamond Golem", monster="diamond_golem",
        xp=120, coins=50,
        goal="Two hearts, one core. Keep BOTH traits and choose the ice: "
             "The golem's core: freezing pulse",
        brief="Two traits both define pulse() — PHP refuses to guess and declares a "
              "fatal collision. Inside the use block, insteadof settles the duel: "
              "IceHeart::pulse insteadof FireHeart; keeps the icy one. The golem "
              "must keep both hearts — only the conflict may die.",
        code='<?php\n'
             'trait FireHeart {\n'
             '    public function pulse() {\n'
             '        return "burning pulse";\n'
             '    }\n'
             '}\n'
             'trait IceHeart {\n'
             '    public function pulse() {\n'
             '        return "freezing pulse";\n'
             '    }\n'
             '}\n'
             'class DiamondGolem {\n'
             '    use FireHeart, IceHeart;\n'
             '}\n'
             '$g = new DiamondGolem();\n'
             'echo "The golem\'s core: " . $g->pulse();\n',
        solution='<?php\n'
                 'trait FireHeart {\n'
                 '    public function pulse() {\n'
                 '        return "burning pulse";\n'
                 '    }\n'
                 '}\n'
                 'trait IceHeart {\n'
                 '    public function pulse() {\n'
                 '        return "freezing pulse";\n'
                 '    }\n'
                 '}\n'
                 'class DiamondGolem {\n'
                 '    use FireHeart, IceHeart {\n'
                 '        IceHeart::pulse insteadof FireHeart;\n'
                 '    }\n'
                 '}\n'
                 '$g = new DiamondGolem();\n'
                 'echo "The golem\'s core: " . $g->pulse();\n',
        tests=[{"type": "output", "expected": "The golem's core: freezing pulse",
                "desc": "the ice heart wins the duel"},
               {"type": "code_contains", "expected": "insteadof",
                "desc": "the collision is resolved with insteadof"},
               {"type": "code_contains", "expected": "FireHeart, IceHeart",
                "desc": "both hearts remain in the golem"}],
        hints=["Fatal collision: both traits define pulse(). Removing a trait is forbidden — resolve it.",
               "The use statement can take a block: use A, B { ... } with an insteadof rule.",
               "use FireHeart, IceHeart { IceHeart::pulse insteadof FireHeart; }"],
    ),

    # ═══════════════════ ZONE 7: EXCEPTION PEAKS ═══════════════════
    dict(
        zone=7, order=1, type="bug_hunt", title="The Unguarded Gate", monster="stormcaller",
        goal="Catch the failure and keep the camp alive: "
             "Blocked: Wrong key! The camp is safe.",
        brief="throw hurls an Exception up the call stack; if NOBODY catches it, the "
              "whole script dies on the spot. try { risky() } catch (Exception $e) "
              "{ ... } is the safety net — $e->getMessage() holds the reason.",
        code='<?php\n'
             'function open_gate($key) {\n'
             '    if ($key != "storm-key") {\n'
             '        throw new Exception("Wrong key!");\n'
             '    }\n'
             '    return "The gate opens.";\n'
             '}\n'
             'echo open_gate("rusty-key");\n'
             'echo " The camp is safe.";\n',
        solution='<?php\n'
                 'function open_gate($key) {\n'
                 '    if ($key != "storm-key") {\n'
                 '        throw new Exception("Wrong key!");\n'
                 '    }\n'
                 '    return "The gate opens.";\n'
                 '}\n'
                 'try {\n'
                 '    echo open_gate("rusty-key");\n'
                 '} catch (Exception $e) {\n'
                 '    echo "Blocked: " . $e->getMessage();\n'
                 '}\n'
                 'echo " The camp is safe.";\n',
        tests=[{"type": "output", "expected": "Blocked: Wrong key! The camp is safe.",
                "desc": "the failure is caught, the camp survives"},
               {"type": "no_error", "desc": "no uncaught exception escapes"}],
        hints=["The exception kills the script before the camp line ever runs.",
               "Wrap the risky call in try { ... } catch (Exception $e) { ... }",
               'In the catch, echo "Blocked: " . $e->getMessage(); — keep the last echo outside.'],
    ),
    dict(
        zone=7, order=2, type="missing_rune", title="The No-Digging Rule", monster="stormcaller",
        goal="climb(120) must work; climb(-5) must throw an InvalidArgumentException.",
        brief="Good functions REFUSE bad input loudly instead of computing nonsense "
              "quietly. Validate first, throw early: "
              "throw new InvalidArgumentException(\"reason\");",
        code='<?php\n'
             'function climb($meters) {\n'
             '    // negative meters means digging. Throw an\n'
             '    // InvalidArgumentException("No digging!") for $meters < 0.\n'
             '    return "Climbed $meters m";\n'
             '}\n'
             'echo climb(120);\n',
        solution='<?php\n'
                 'function climb($meters) {\n'
                 '    // negative meters means digging. Throw an\n'
                 '    // InvalidArgumentException("No digging!") for $meters < 0.\n'
                 '    if ($meters < 0) {\n'
                 '        throw new InvalidArgumentException("No digging!");\n'
                 '    }\n'
                 '    return "Climbed $meters m";\n'
                 '}\n'
                 'echo climb(120);\n',
        tests=[{"type": "output", "expected": "Climbed 120 m",
                "desc": "honest climbing still works"},
               {"type": "throws", "call": "climb(-5)",
                "exception": "InvalidArgumentException",
                "desc": "digging is loudly refused"}],
        hints=["Add a guard at the TOP of the function, before the return.",
               "if ($meters < 0) { throw ... }",
               'if ($meters < 0) { throw new InvalidArgumentException("No digging!"); }'],
    ),
    dict(
        zone=7, order=3, type="bug_hunt", title="The Wrong Alarm", monster="stormcaller",
        goal="A 60° slope must trigger evacuation: EVACUATE: Avalanche risk!",
        brief="Custom exception classes (class AvalancheException extends Exception) "
              "let catch blocks listen for SPECIFIC dangers. A catch for "
              "AvalancheException ignores a plain Exception flying past — throw the "
              "type your catchers are listening for.",
        code='<?php\n'
             'class AvalancheException extends Exception {}\n'
             'function check_slope($angle) {\n'
             '    if ($angle > 45) {\n'
             '        throw new Exception("Avalanche risk!");\n'
             '    }\n'
             '    return "Slope is safe.";\n'
             '}\n'
             'try {\n'
             '    echo check_slope(60);\n'
             '} catch (AvalancheException $e) {\n'
             '    echo "EVACUATE: " . $e->getMessage();\n'
             '}\n',
        solution='<?php\n'
                 'class AvalancheException extends Exception {}\n'
                 'function check_slope($angle) {\n'
                 '    if ($angle > 45) {\n'
                 '        throw new AvalancheException("Avalanche risk!");\n'
                 '    }\n'
                 '    return "Slope is safe.";\n'
                 '}\n'
                 'try {\n'
                 '    echo check_slope(60);\n'
                 '} catch (AvalancheException $e) {\n'
                 '    echo "EVACUATE: " . $e->getMessage();\n'
                 '}\n',
        tests=[{"type": "output", "expected": "EVACUATE: Avalanche risk!",
                "desc": "the specific alarm fires"},
               {"type": "throws", "call": "check_slope(60)",
                "exception": "AvalancheException",
                "desc": "steep slopes throw the avalanche type"},
               {"type": "no_error", "desc": "nothing escapes uncaught"}],
        hints=["The catch listens for AvalancheException, but a plain Exception flew past it.",
               "The throw and the catch must speak the same type.",
               "Throw new AvalancheException(...) instead of new Exception(...)."],
    ),
    dict(
        zone=7, order=4, type="oracle", title="The Ritual of Cleanup", monster="stormcaller",
        goal="Predict the ritual's exact chant, word by word.",
        brief="finally ALWAYS runs — after the try, after the catch, even squeezing in "
              "before a return leaves the function. It is where cleanup lives. Trace "
              "the order carefully.",
        code='<?php\n'
             'function ritual() {\n'
             '    try {\n'
             '        echo "begin ";\n'
             '        throw new Exception("storm");\n'
             '    } catch (Exception $e) {\n'
             '        echo "caught ";\n'
             '        return "done";\n'
             '    } finally {\n'
             '        echo "cleanup ";\n'
             '    }\n'
             '}\n'
             'echo ritual();\n',
        solution='<?php\n'
                 'function ritual() {\n'
                 '    try {\n'
                 '        echo "begin ";\n'
                 '        throw new Exception("storm");\n'
                 '    } catch (Exception $e) {\n'
                 '        echo "caught ";\n'
                 '        return "done";\n'
                 '    } finally {\n'
                 '        echo "cleanup ";\n'
                 '    }\n'
                 '}\n'
                 'echo ritual();\n',
        tests=[],
        choices=["begin caught cleanup done", "begin caught done",
                 "begin cleanup caught done", "begin caught done cleanup"],
        correct=0, hints=[],
    ),
    dict(
        zone=7, order=5, type="bug_hunt", title="The Deaf Forecaster", monster="stormcaller",
        goal='forecast("gale") is not a number — the station must report: '
             'Reading problem: Not a number',
        brief="One try can have MULTIPLE catch blocks, each listening for a different "
              "exception type — PHP picks the first that matches. Catch precisely: a "
              "net for ValueError does nothing when a TypeError flies by.",
        code='<?php\n'
             'function forecast($data) {\n'
             '    if ($data === "") {\n'
             '        throw new ValueError("Empty scroll");\n'
             '    }\n'
             '    if (!is_numeric($data)) {\n'
             '        throw new TypeError("Not a number");\n'
             '    }\n'
             '    return "Wind speed: $data";\n'
             '}\n'
             'try {\n'
             '    echo forecast("gale");\n'
             '} catch (ValueError $e) {\n'
             '    echo "Scroll problem: " . $e->getMessage();\n'
             '}\n',
        solution='<?php\n'
                 'function forecast($data) {\n'
                 '    if ($data === "") {\n'
                 '        throw new ValueError("Empty scroll");\n'
                 '    }\n'
                 '    if (!is_numeric($data)) {\n'
                 '        throw new TypeError("Not a number");\n'
                 '    }\n'
                 '    return "Wind speed: $data";\n'
                 '}\n'
                 'try {\n'
                 '    echo forecast("gale");\n'
                 '} catch (ValueError $e) {\n'
                 '    echo "Scroll problem: " . $e->getMessage();\n'
                 '} catch (TypeError $e) {\n'
                 '    echo "Reading problem: " . $e->getMessage();\n'
                 '}\n',
        tests=[{"type": "output", "expected": "Reading problem: Not a number",
                "desc": "the TypeError is caught and reported"},
               {"type": "no_error", "desc": "nothing escapes the station"}],
        hints=["forecast(\"gale\") throws a TypeError — but the only catch listens for ValueError.",
               "Add a SECOND catch block after the first.",
               'catch (TypeError $e) { echo "Reading problem: " . $e->getMessage(); }'],
    ),
    dict(
        zone=7, order=6, type="bug_hunt", title="The Precision Observatory", monster="deprecat",
        goal="Demand precision: enable strict types and set the dial with a true int: "
             "Set to 7°C",
        brief="declare(strict_types=1); at the very top of a file turns off PHP's "
              "forgiving type coercion: an int parameter then accepts ONLY an int. "
              "Sloppy calls that 'sort of worked' become honest errors you fix at the "
              "source — here, pass 7, not \"7 degrees\".",
        code='<?php\n'
             'function set_temperature(int $celsius) {\n'
             '    return "Set to {$celsius}°C";\n'
             '}\n'
             'echo set_temperature("7 degrees");\n',
        solution='<?php\n'
                 'declare(strict_types=1);\n'
                 'function set_temperature(int $celsius) {\n'
                 '    return "Set to {$celsius}°C";\n'
                 '}\n'
                 'echo set_temperature(7);\n',
        tests=[{"type": "output", "expected": "Set to 7°C",
                "desc": "the dial reads exactly 7"},
               {"type": "code_contains", "expected": "strict_types=1",
                "desc": "the observatory enforces strict types"},
               {"type": "no_error", "desc": "no type errors"},
               {"type": "no_warnings", "desc": "no coercion grumbles"}],
        hints=["Two changes: enable strict types at the top, and fix the sloppy call.",
               "declare(strict_types=1); must be the FIRST statement after <?php.",
               "Add the declare line, then call set_temperature(7) with a real integer."],
    ),
    dict(
        zone=7, order=7, type="boss", title="BOSS: Stormcaller", monster="stormcaller",
        xp=120, coins=50,
        goal="The beacon must ALWAYS light, storm or no storm: "
             "Warning: A tempest approaches! Beacon lit.",
        brief="The Stormcaller hurls a StormException from deep in the reading chain. "
              "You may NOT remove the throw — storms are real. Catch it at the right "
              "altitude so the warning is spoken AND the beacon still lights.",
        code='<?php\n'
             'class StormException extends Exception {}\n'
             'function read_sky() {\n'
             '    throw new StormException("A tempest approaches!");\n'
             '}\n'
             'function warn_villages() {\n'
             '    return read_sky();\n'
             '}\n'
             '// The beacon must ALWAYS light, storm or not.\n'
             'echo warn_villages();\n'
             'echo " Beacon lit.";\n',
        solution='<?php\n'
                 'class StormException extends Exception {}\n'
                 'function read_sky() {\n'
                 '    throw new StormException("A tempest approaches!");\n'
                 '}\n'
                 'function warn_villages() {\n'
                 '    return read_sky();\n'
                 '}\n'
                 '// The beacon must ALWAYS light, storm or not.\n'
                 'try {\n'
                 '    echo warn_villages();\n'
                 '} catch (StormException $e) {\n'
                 '    echo "Warning: " . $e->getMessage();\n'
                 '}\n'
                 'echo " Beacon lit.";\n',
        tests=[{"type": "output",
                "expected": "Warning: A tempest approaches! Beacon lit.",
                "desc": "warning spoken, beacon lit"},
               {"type": "throws", "call": "read_sky()", "exception": "StormException",
                "desc": "the storm still rages (throw not removed)"},
               {"type": "no_error", "desc": "nothing escapes uncaught"}],
        hints=["You cannot silence the storm — catch it where the beacon code can still run.",
               "Wrap ONLY the warn_villages() call in try/catch; keep the beacon echo outside.",
               'catch (StormException $e) { echo "Warning: " . $e->getMessage(); }'],
    ),
]
