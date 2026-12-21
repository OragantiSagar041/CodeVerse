"""Deep beginner-friendly explanations, analogies, code examples, and visual diagram types for all 380 modules."""

from .syllabus import SYLLABUS

# Hand-authored deep guides for key foundational & core modules.
CURATED = {
    "python-mod-1": {
        "overview": (
            "Python is one of the easiest and most popular programming languages in the world. "
            "Created by Guido van Rossum and first released in 1991, it was designed so code reads "
            "almost like plain English. Instead of forcing beginners to wrestle with complicated "
            "punctuation, Python uses clean indentation and simple words. Today it powers web apps, "
            "automation scripts, data science, robotics, and artificial intelligence."
        ),
        "why_it_matters": (
            "Companies like Google, NASA, Netflix, and Instagram use Python to automate boring work, "
            "analyze massive datasets, build backend APIs, and train AI models."
        ),
        "analogy": (
            "If programming languages are tools, Python is a Swiss Army knife with clear labels on "
            "every blade — easy enough for your first project, powerful enough for real software."
        ),
        "subtopics": {
            "Python history": "Created by Guido van Rossum in the late 1980s and released in 1991 (named after Monty Python, not the snake!).",
            "features": "Readable syntax, dynamic typing, huge standard library, cross-platform (Windows/Mac/Linux), and free open source.",
            "installation": "Download Python 3 from python.org (or use CodeVerse right here with zero install!) and verify with python --version.",
            "interpreter": "Python reads and executes your code one line at a time so you get instant feedback when learning.",
            "REPL": "Read-Eval-Print Loop: an interactive prompt (>>>) where you type one line, press Enter, and see the result right away.",
            "IDE": "Integrated Development Environment (like VS Code or PyCharm): a smart notebook with colors, autocomplete, and debugging.",
            "first program": "Your first program prints a message to the screen using print(\"Hello, world!\").",
        },
        "code_example": (
            '# Your very first Python program\n'
            'print("Hello, CodeVerse!")\n'
            'print("EAST")  # Move Pip one tile east'
        ),
        "breakdown": [
            "# ... — a comment for humans; Python completely ignores everything after # on that line.",
            "print(...) — a built-in command that displays output in the console.",
            '"Hello, CodeVerse!" — quotation marks tell Python this is text (a string), not a command.',
        ],
        "visual": "pipeline",
    },
    "python-mod-2": {
        "overview": (
            "Syntax is the grammar of Python. Just like English sentences need spelling and punctuation "
            "so readers understand them, Python needs correct indentation, spelling, quotes, and colons. "
            "Unlike C, C++, or Java which use curly braces { }, Python uses leading spaces (usually 4 spaces) "
            "to group lines that belong together."
        ),
        "why_it_matters": (
            "Most beginner errors are tiny syntax mistakes. Once you recognize how Python reads lines, "
            "spaces, keywords, and expressions, reading ANY Python program becomes effortless."
        ),
        "analogy": (
            "Think of indentation like bullet points inside an outline — items pushed to the right belong "
            "under the heading directly above them."
        ),
        "subtopics": {
            "Indentation": "Leading spaces (standard: 4 spaces) define code blocks under if, for, while, and def.",
            "comments": "Lines starting with # explain why code exists; Python skips them when running.",
            "keywords": "Reserved words like if, for, def, return, True, False — you cannot use them as variable names.",
            "identifiers": "Names you invent for variables or functions (letters, digits, underscore; cannot start with a digit).",
            "statements": "A complete instruction Python executes, such as x = 5 or print(x).",
            "expressions": "A piece of code that produces a value, such as 2 + 3 or \"EA\" + \"ST\".",
        },
        "code_example": (
            'energy = 5               # statement (variable assignment)\n'
            'if energy > 3:           # keyword + expression + colon\n'
            '    print("Ready!")      # indented 4 spaces (inside if)'
        ),
        "breakdown": [
            "energy = 5 — assigns the value 5 to the identifier named energy.",
            "if energy > 3: — colon (:) tells Python an indented block starts on the next line.",
            "4 spaces before print — groups that line inside the if block.",
        ],
        "visual": "branch",
    },
    "python-mod-3": {
        "overview": (
            "A variable is a named label attached to a value stored in computer memory. "
            "In Python you don't need to declare a variable's type ahead of time — Python figures it out "
            "automatically when you assign a value using =. You can update the value later, reuse it in "
            "calculations, or assign several variables at once."
        ),
        "why_it_matters": (
            "Every game score, player health bar, shopping cart total, and username is stored in a variable. "
            "Without variables, programs could never remember anything from one line to the next."
        ),
        "analogy": (
            "A variable is like a labelled storage box in a workshop. The label is the variable name "
            "(e.g., coins), and whatever is currently inside is its value (e.g., 10)."
        ),
        "subtopics": {
            "Declaration": "Python creates a variable the moment you assign a value to it with =.",
            "assignment": "The = sign stores the value on the right inside the variable name on the left.",
            "naming conventions": "Use lowercase_with_underscores (snake_case) and clear descriptive names.",
            "multiple assignment": "Assign several variables in one line: x, y = 2, 5.",
            "dynamic typing": "A variable can point to an int first and a string later (though keeping types consistent is cleaner).",
        },
        "code_example": (
            'coins = 0\n'
            'coins = coins + 5        # read old value (0), add 5, store back\n'
            'player, lives = "Pip", 3 # multiple assignment\n'
            'print(player, coins, lives)'
        ),
        "breakdown": [
            "coins = 0 — creates the box labelled coins containing 0.",
            "coins = coins + 5 — evaluates the right side first (0 + 5 = 5), then updates coins.",
            'player, lives = "Pip", 3 — assigns two variables at the same time.',
        ],
        "visual": "memory",
    },
    "python-mod-4": {
        "overview": (
            "Every value in Python has a data type that tells the computer what kind of information it is "
            "and what operations make sense on it. You can add two numbers (2 + 3 = 5), join two strings "
            '("Hi " + "Pip" = "Hi Pip"), or check a True/False boolean flag.'
        ),
        "why_it_matters": (
            "Understanding data types prevents bugs like trying to add a word to a number, or comparing "
            'the text "10" with the integer 10.'
        ),
        "analogy": (
            "Like shipping boxes labelled FRAGILE, LIQUID, or DOCUMENTS — each type tells handlers "
            "what's inside and how to treat it."
        ),
        "subtopics": {
            "int": "Whole numbers with no decimal point, like -3, 0, 42.",
            "float": "Decimal numbers, like 3.14 or 0.5.",
            "complex": "Math numbers with an imaginary part, like 2 + 3j.",
            "bool": "Exactly two values: True or False — used for decisions.",
            "str": "Text inside single or double quotes, like \"EAST\".",
            "None": "Represents 'nothing' or 'no value yet'.",
            "bytes": "Raw immutable sequences of byte values (0–255), used for files and networks.",
            "bytearray": "Like bytes, but mutable (you can change individual bytes).",
            "memoryview": "A zero-copy window into binary data for high-performance code.",
        },
        "code_example": (
            'level = 1          # int\n'
            'speed = 2.5        # float\n'
            'alive = True       # bool\n'
            'name = "Pip"       # str\n'
            'target = None      # NoneType'
        ),
        "breakdown": [
            "1 vs 1.0 — 1 is an int (whole number); 1.0 is a float (decimal).",
            "True / False — always start with a capital letter in Python.",
            "None — useful when a search or variable has no result yet.",
        ],
        "visual": "collection",
    },
    "python-mod-10": {
        "overview": (
            "Conditions let your program make decisions instead of doing the exact same thing every time. "
            "Using if, elif (else if), and else, Python checks whether a rule is True or False and takes "
            "the matching branch."
        ),
        "why_it_matters": (
            "Every login check, game collision, traffic light, recommendation, and error guard is built "
            "from conditional logic."
        ),
        "analogy": (
            "A fork in a forest trail: IF there is a river, take the bridge; ELSE walk straight ahead."
        ),
        "subtopics": {
            "if": "Runs its indented block only when the condition is True.",
            "elif": "Checks another condition if the previous if/elif was False.",
            "else": "Fallback block that runs when none of the conditions above matched.",
            "nested conditions": "An if statement placed inside another if block for multi-step rules.",
            "ternary expressions": "Short one-line decision: x = 'go' if open else 'stop'.",
            "match-case": "Clean pattern matching (Python 3.10+) for comparing one value against many options.",
        },
        "code_example": (
            'fuel = 40\n'
            'if fuel >= 70:\n'
            '    print("FULL")\n'
            'elif fuel >= 30:\n'
            '    print("MEDIUM")\n'
            'else:\n'
            '    print("LOW")'
        ),
        "breakdown": [
            "Check highest threshold first (70 before 30), otherwise 80 would match >= 30 first.",
            "Only ONE branch of an if/elif/else chain ever runs.",
        ],
        "visual": "branch",
    },
    "python-mod-11": {
        "overview": (
            "Loops repeat a block of code automatically so you don't copy-paste the same line 100 times. "
            "A for loop repeats a known number of times (or visits every item in a list). "
            "A while loop repeats as long as a condition stays True."
        ),
        "why_it_matters": (
            "Loops power animations, game frames, processing thousands of database rows, scanning files, "
            "and almost every algorithm in computer science."
        ),
        "analogy": (
            "Instead of writing 'take a step' ten times on a map, write 'take 10 steps'."
        ),
        "subtopics": {
            "for": "Iterates over a sequence such as range(5), a list, or characters in a string.",
            "while": "Keeps repeating while its condition evaluates to True.",
            "nested loops": "A loop inside another loop — ideal for 2D grids and tables.",
            "range()": "Generates numbers: range(5) produces 0, 1, 2, 3, 4 (stops before 5!).",
            "loop else": "Runs only if the loop finished normally without hitting break.",
        },
        "code_example": (
            'for step in range(4):\n'
            '    print("EAST")    # runs 4 times: step = 0, 1, 2, 3\n\n'
            'fuel = 3\n'
            'while fuel > 0:\n'
            '    print("MOVE")\n'
            '    fuel = fuel - 1'
        ),
        "breakdown": [
            "range(4) gives 4 numbers: 0, 1, 2, 3 — it stops BEFORE 4.",
            "fuel = fuel - 1 prevents an infinite while loop.",
        ],
        "visual": "loop",
    },
}


def pick_visual(world, title):
    t = title.lower()
    if world == "sql" or any(k in t for k in ("database", "table", "query", "join", "sql", "index", "warehouse")):
        return "database"
    if any(k in t for k in ("compil", "interpret", "intro", "architect", "jvm", "deploy", "build", "module", "package")):
        return "pipeline"
    if any(k in t for k in ("variable", "memory", "pointer", "alloc", "heap", "stack", "struct", "union", "reference")):
        return "memory"
    if any(k in t for k in ("condition", "control", "branch", "operator", "logic", "error", "exception", "security")):
        return "branch"
    if any(k in t for k in ("loop", "iterat", "generator", "timer", "async", "event", "thread", "concur")):
        return "loop"
    if any(k in t for k in ("list", "array", "tuple", "set", "dict", "map", "collection", "container", "stl", "stream")):
        return "collection"
    if any(k in t for k in ("function", "method", "class", "oop", "inherit", "polymorph", "closure", "decorator", "template", "lambda")):
        return "function"
    if any(k in t for k in ("data structure", "algorithm", "recurs", "sort", "search", "graph", "tree", "dynamic")):
        return "dsa"
    return "pipeline"


def default_example(world, title, first_topic):
    if world == "python":
        return f'# Practice: {title}\n# Sub-topic focus: {first_topic}\nprint("Exploring {title}")'
    if world == "c":
        return f'#include <stdio.h>\nint main(void) {{\n    /* Focus: {first_topic} */\n    printf("Exploring {title}\\n");\n    return 0;\n}}'
    if world == "cpp":
        return f'#include <iostream>\nint main() {{\n    // Focus: {first_topic}\n    std::cout << "Exploring {title}\\n";\n    return 0;\n}}'
    if world == "java":
        return f'public class Main {{\n    public static void main(String[] args) {{\n        // Focus: {first_topic}\n        System.out.println("Exploring {title}");\n    }}\n}}'
    if world == "javascript":
        return f'// Practice: {title}\n// Sub-topic focus: {first_topic}\nconsole.log("Exploring {title}");'
    return f'-- Practice: {title}\n-- Sub-topic focus: {first_topic}\nSELECT * FROM shipments LIMIT 5;'


def get_lesson(mod):
    mid = mod["id"]
    if mid in CURATED:
        return CURATED[mid]
    world = mod["world"]
    lang_name = {
        "python": "Python",
        "c": "C",
        "cpp": "C++",
        "java": "Java",
        "javascript": "JavaScript",
        "sql": "SQL",
    }.get(world, world.upper())
    topics = [t.strip() for t in mod["topics"].split(",") if t.strip()]
    first = topics[0] if topics else mod["title"]
    level_hint = {
        1: "Start slowly, type every symbol yourself, and run small examples to see what changes.",
        2: "Connect this idea to variables, conditions, and loops you already learned.",
        3: "Focus on clean structure, reusable patterns, and testing edge cases.",
        4: "Pay attention to performance, memory safety, and how real production code uses this.",
        5: "Combine this concept with architecture, testing, and deployment to build complete systems.",
    }.get(mod["level"], "")

    return {
        "overview": (
            f"{mod['title']} is Module {mod['number']:02d} in the {lang_name} curriculum "
            f"(Level {mod['level']} · {mod['level_name']}). "
            f"In this module you learn how {lang_name} handles {mod['topics']}. {level_hint}"
        ),
        "why_it_matters": (
            f"Developers working with {lang_name} rely on {mod['title'].lower()} to solve real-world "
            f"problems related to {mod['level_focus'].lower()} — writing clearer, safer, and faster programs."
        ),
        "analogy": (
            f"Think of {mod['title']} like adding a specialized tool to your {lang_name} workbench: "
            f"once you master {first}, the remaining pieces ({', '.join(topics[1:3]) or mod['title']}) "
            f"fit together naturally."
        ),
        "subtopics": {
            t: f"Learn what '{t}' does in {lang_name}, read its syntax carefully, and test a tiny example in the code editor."
            for t in topics
        },
        "code_example": default_example(world, mod["title"], first),
        "breakdown": [
            f"Focus first on '{first}' — understand what goes in and what comes out.",
            "Watch the tagged YouTube tutorial above while checking off each sub-topic below.",
            "Try modifying one line at a time in the Playground or linked mission to observe the effect.",
        ],
        "visual": pick_visual(world, mod["title"]),
    }


def pick_subtopic_visual(subtopic, fallback):
    s = subtopic.lower()
    if any(k in s for k in ("history", "origin", "version", "c99", "c11", "c17", "c23", "c++11", "c++17", "c++20")):
        return "timeline"
    if any(k in s for k in ("install", "setup", "download", "pip", "venv", "docker", "deploy", "cmake", "maven", "gradle", "npm")):
        return "steps"
    if any(k in s for k in ("repl", "interactive", "shell", "prompt")):
        return "repl"
    if any(k in s for k in ("ide", "editor", "debug", "pdb", "gdb", "breakpoint", "vs code", "pycharm")):
        return "ide"
    if any(k in s for k in ("first program", "hello", "print", "output", "cout", "printf", "console", "println")):
        return "console"
    if any(k in s for k in ("interpret", "compil", "bytecode", "jvm", "jit", "link", "assembl", "preprocess", "execut")):
        return "pipeline"
    if any(k in s for k in ("var", "pointer", "memory", "heap", "stack", "alloc", "address", "malloc", "free", "ref", "struct", "union")):
        return "memory"
    if any(k in s for k in ("if", "else", "elif", "switch", "match", "ternary", "condit", "bool", "error", "except", "try", "catch", "assert")):
        return "branch"
    if any(k in s for k in ("for", "while", "loop", "range", "break", "continue", "generat", "yield", "iterat", "async", "await", "thread")):
        return "loop"
    if any(k in s for k in ("sql", "table", "row", "column", "select", "where", "join", "group", "index", "view", "schema", "query", "cte", "window")):
        return "database"
    if any(k in s for k in ("list", "array", "tuple", "set", "dict", "map", "hash", "queue", "tree", "graph", "search", "sort", "dp", "dynamic", "slice")):
        return "dsa"
    if any(k in s for k in ("func", "method", "def", "class", "object", "oop", "inherit", "polymorph", "lambda", "closure", "decorat", "template")):
        return "function"
    return fallback


SUBTOPIC_CURATED = {
    "Python history": {
        "detail": (
            "Guido van Rossum began creating Python in December 1989 at CWI in the Netherlands as a fun hobby project "
            "during Christmas break. He released Python 0.9.0 in February 1991. Python 2 arrived in 2000, and Python 3 "
            "(the modern standard you learn today) launched in 2008. Its name comes from the British comedy group "
            "'Monty Python's Flying Circus' — not the snake!"
        ),
        "analogy": "Like a house designed from day one to have wide hallways and big labeled doors so nobody gets lost inside.",
        "example": "import sys\nprint(sys.version)  # Shows your Python version (e.g. 3.12)",
        "visual": "timeline",
    },
    "features": {
        "detail": (
            "Python became #1 for beginners and professionals because it combines simplicity with power: "
            "(1) Clean English-like syntax, (2) Dynamic typing (no need to write 'int' before every number), "
            "(3) Batteries-included standard library (math, files, web, dates built right in), "
            "(4) Cross-platform (runs on Windows, macOS, Linux), and (5) Free & open-source with a massive ecosystem."
        ),
        "analogy": "Like a smartphone that already ships with a camera, map, clock, and calculator — plus millions of apps you can add anytime.",
        "example": 'import math\nprint(math.sqrt(16))  # 4.0 (built-in library!)',
        "visual": "pipeline",
    },
    "installation": {
        "detail": (
            "To run Python on your own computer: download Python 3 from python.org, check the box 'Add Python to PATH' "
            "on Windows during install, finish setup, then open a terminal and type `python --version`. "
            "In CodeVerse, Python is ALREADY set up for you inside the browser — no installation required!"
        ),
        "analogy": "Installing Python is like installing a kitchen stove before you can cook recipes on it.",
        "example": "# Run in your terminal (outside CodeVerse)\npython --version\n# Output: Python 3.12.x",
        "visual": "steps",
    },
    "interpreter": {
        "detail": (
            "The Python interpreter is the program that reads your `.py` code line by line, translates each line into "
            "instructions the computer understands, and runs it immediately. Because it executes one line at a time, "
            "you can test small ideas quickly and spot mistakes on the exact line where they happen."
        ),
        "analogy": "Like a live translator sitting beside you, speaking each sentence to the audience right after you say it.",
        "example": 'print("Line 1 runs first")\nprint("Line 2 runs second")\nprint("Line 3 runs third")',
        "visual": "pipeline",
    },
    "REPL": {
        "detail": (
            "REPL stands for Read-Eval-Print Loop. When you type `python` in a terminal with no filename, you see the "
            "`>>>` prompt. It Reads your line, Evaluates (calculates) it, Prints the result immediately, and Loops back "
            "for the next line — perfect for quick experiments and using Python like a super calculator."
        ),
        "analogy": "Like chatting with a friend back-and-forth instead of writing a whole letter first.",
        "example": ">>> 2 + 3\n5\n>>> \"Hi \" * 3\n'Hi Hi Hi '",
        "visual": "repl",
    },
    "IDE": {
        "detail": (
            "An IDE (Integrated Development Environment) like VS Code or PyCharm is the workspace programmers use to "
            "write larger projects. It gives you syntax highlighting (colors), line numbers, autocomplete suggestions, "
            "error squiggles, file explorers, and a built-in Run button and debugger."
        ),
        "analogy": "Like a carpenter's full workbench with lights, rulers, and organized drawers instead of working on the floor.",
        "example": "# Inside an IDE you edit files like main.py\n# with colors, autocomplete, and a Run button.",
        "visual": "ide",
    },
    "first program": {
        "detail": (
            "By tradition, every programmer's very first program prints a greeting to the screen. In Python it takes "
            "just ONE line! Running it confirms your editor works, teaches you how `print()` sends output to the console, "
            "and shows how quotation marks hold text (strings)."
        ),
        "analogy": "Like testing a new microphone by saying 'Hello, 1-2-3!' and hearing your voice come through the speakers.",
        "example": 'print("Hello, World!")\nprint("I am learning Python!")',
        "visual": "console",
    },
}


def build_subtopic_details(mod, lesson):
    world = mod["world"]
    lang_name = {
        "python": "Python",
        "c": "C",
        "cpp": "C++",
        "java": "Java",
        "javascript": "JavaScript",
        "sql": "SQL",
    }.get(world, world.upper())
    details = {}
    for raw_t in mod["topics"].split(","):
        t = raw_t.strip()
        if not t:
            continue
        if t in SUBTOPIC_CURATED:
            details[t] = SUBTOPIC_CURATED[t]
            continue
        base_desc = lesson.get("subtopics", {}).get(t) or f"Understand how {t} works in {lang_name}."
        details[t] = {
            "detail": (
                f"{base_desc} In {lang_name} ({mod['title']}), '{t}' is an essential building block "
                f"for Level {mod['level']} · {mod['level_name']} developers. Start by reading the syntax carefully, "
                f"predict what the output should be before running, and experiment by changing one value at a time."
            ),
            "analogy": (
                f"Think of '{t}' as one clear step inside your {mod['title']} toolkit — master this single piece first "
                f"and combining it with the rest of {mod['title']} becomes much easier."
            ),
            "example": default_example(world, mod["title"], t),
            "visual": pick_subtopic_visual(t, lesson.get("visual", "pipeline")),
        }
    return details


QUIZ_CURATED = {
    "python-mod-1": [
        {
            "question": "Who created Python and when was it first released?",
            "options": [
                "Guido van Rossum, 1991",
                "Dennis Ritchie, 1972",
                "James Gosling, 1995",
                "Brendan Eich, 1995",
            ],
            "answer": 0,
            "explanation": "Guido van Rossum created Python in late 1989 and first released it in 1991.",
        },
        {
            "question": "What does REPL stand for?",
            "options": [
                "Run-Edit-Print-Link",
                "Read-Eval-Print Loop",
                "Repeat-Error-Parse Line",
                "Rapid-Editor-Python Launcher",
            ],
            "answer": 1,
            "explanation": "REPL stands for Read-Eval-Print Loop — the interactive >>> prompt.",
        },
        {
            "question": "How does the Python interpreter execute code?",
            "options": [
                "Only after converting to C++",
                "It reads and runs code line by line",
                "It requires an internet connection",
                "Only on Linux computers",
            ],
            "answer": 1,
            "explanation": "An interpreter reads and executes instructions line by line for immediate feedback.",
        },
        {
            "question": "Which line is a valid first Python program that prints Hello?",
            "options": [
                'echo "Hello"',
                'System.out.println("Hello")',
                'print("Hello")',
                'printf("Hello")',
            ],
            "answer": 2,
            "explanation": 'Python uses print("Hello") to output text to the console.',
        },
        {
            "question": "What is an IDE (like VS Code or PyCharm) mainly used for?",
            "options": [
                "Playing music while coding",
                "Writing, highlighting, running, and debugging code",
                "Replacing your computer's CPU",
                "Buying domain names",
            ],
            "answer": 1,
            "explanation": "An IDE combines a smart code editor, colors, autocomplete, Run button, and debugger.",
        },
    ],
    "python-mod-2": [
        {
            "question": "How does Python group lines inside an if block or loop?",
            "options": [
                "Curly braces { }",
                "Square brackets [ ]",
                "Indentation (leading spaces)",
                "Semicolons ;",
            ],
            "answer": 2,
            "explanation": "Python uses indentation (usually 4 spaces) to define code blocks.",
        },
        {
            "question": "Which symbol starts a single-line comment in Python?",
            "options": ["//", "#", "--", "/*"],
            "answer": 1,
            "explanation": "Everything after # on a line is ignored by Python.",
        },
        {
            "question": "Which of these is a valid Python variable name?",
            "options": ["2score", "my-score", "my_score", "for"],
            "answer": 2,
            "explanation": "Identifiers cannot start with a digit, contain hyphens, or be reserved keywords like for.",
        },
        {
            "question": "Which punctuation mark ends an if or for header line in Python?",
            "options": [";", ":", ".", ","],
            "answer": 1,
            "explanation": "A colon (:) tells Python an indented block starts on the next line.",
        },
        {
            "question": "Which of these is an expression (produces a value)?",
            "options": ["2 + 3", "import math", "pass", "# note"],
            "answer": 0,
            "explanation": "An expression evaluates to a value; 2 + 3 evaluates to 5.",
        },
    ],
    "python-mod-3": [
        {
            "question": "What does the = operator do in Python?",
            "options": [
                "Checks if two values are equal",
                "Assigns the right-side value to the left-side variable",
                "Deletes a variable",
                "Prints a value",
            ],
            "answer": 1,
            "explanation": "Single = assigns a value; double == compares values.",
        },
        {
            "question": "After coins = 0 followed by coins = coins + 5, what is coins?",
            "options": ["0", "5", "05", "Error"],
            "answer": 1,
            "explanation": "Python evaluates coins + 5 (0 + 5 = 5) and stores 5 back into coins.",
        },
        {
            "question": "What is dynamic typing in Python?",
            "options": [
                "Variables automatically animate on screen",
                "You don't need to declare a variable's type before assigning",
                "Only numbers are allowed",
                "Variables cannot change values",
            ],
            "answer": 1,
            "explanation": "Python infers the type automatically when a value is assigned.",
        },
        {
            "question": "Which line assigns two variables in one statement?",
            "options": ["x = y = 1, 2", "x, y = 1, 2", "var x 1; y 2", "x -> 1, y -> 2"],
            "answer": 1,
            "explanation": "Multiple assignment uses commas: x, y = 1, 2.",
        },
        {
            "question": "Which naming style is standard for Python variables?",
            "options": ["snake_case", "kebab-case", "UPPER-DASH", "123_start"],
            "answer": 0,
            "explanation": "Python convention (PEP 8) recommends lowercase_with_underscores (snake_case).",
        },
    ],
}


def build_quiz(mod, lesson):
    mid = mod["id"]
    if mid in QUIZ_CURATED:
        return QUIZ_CURATED[mid]
    world = mod["world"]
    lang_name = {
        "python": "Python",
        "c": "C",
        "cpp": "C++",
        "java": "Java",
        "javascript": "JavaScript",
        "sql": "SQL",
    }.get(world, world.upper())
    topics = [t.strip() for t in mod["topics"].split(",") if t.strip()]
    first = topics[0] if topics else mod["title"]
    second = topics[1] if len(topics) > 1 else first
    other_langs = [l for l in ("Python", "C", "C++", "Java", "JavaScript", "SQL") if l != lang_name]
    return [
        {
            "question": f"Which language world teaches Module {mod['number']:02d}: {mod['title']}?",
            "options": [lang_name, other_langs[0], other_langs[1], other_langs[2]],
            "answer": 0,
            "explanation": f"{mod['title']} is Module {mod['number']:02d} in the {lang_name} curriculum.",
        },
        {
            "question": f"Which of these is a sub-topic covered in '{mod['title']}'?",
            "options": [first, "HTML canvas audio driver", "BIOS firmware flashing", "Quantum soldering"],
            "answer": 0,
            "explanation": f"This module specifically covers: {mod['topics']}.",
        },
        {
            "question": f"What difficulty level is '{mod['title']}' in CodeVerse?",
            "options": [
                f"Level {mod['level']} · {mod['level_name']}",
                "Level 99 · Secret",
                "Unranked",
                "Hardware only",
            ],
            "answer": 0,
            "explanation": f"It belongs to Level {mod['level']} · {mod['level_name']} ({mod['level_focus']}).",
        },
        {
            "question": f"What is the best first step when practicing '{second}' in {lang_name}?",
            "options": [
                "Copy-paste without reading it",
                "Read the syntax, predict the output, and test a small example",
                "Memorize every line without running code",
                "Skip all error messages",
            ],
            "answer": 1,
            "explanation": "Predicting output before running builds real mental models and faster debugging skills.",
        },
        {
            "question": f"Why do developers use {mod['title']} in real {lang_name} projects?",
            "options": [
                f"To solve problems related to {mod['level_focus'].lower()}",
                "Only to make files larger",
                "To prevent code from ever running",
                "It is never used in real projects",
            ],
            "answer": 0,
            "explanation": lesson.get("why_it_matters", ""),
        },
    ]


def get_module_with_lesson(mid):
    for mod in SYLLABUS:
        if mod["id"] == mid:
            lesson = get_lesson(mod)
            return {
                **mod,
                "lesson": {
                    **lesson,
                    "subtopic_details": build_subtopic_details(mod, lesson),
                    "quiz": build_quiz(mod, lesson),
                },
            }
    return None
