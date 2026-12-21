"""Authored expeditions. Public projections never include assessment fixtures or solutions."""

from copy import deepcopy

WORLDS = [
    (
        "python",
        "Python",
        "Robot Adventure",
        "Guide Pip through the overgrown ruins of an abandoned research station.",
        "Verdant Reach",
        "#b7ef84",
        "PY",
        "Pip",
    ),
    (
        "c",
        "C",
        "Memory Engineer",
        "Bring a dormant memory core online, one carefully addressed cell at a time.",
        "Copper Foundry",
        "#ffbb73",
        "C",
        "Circuit",
    ),
    (
        "cpp",
        "C++",
        "Kingdom Builder",
        "Rebuild the hilltop kingdom with a finite stock of timber and stone.",
        "Violet Keep",
        "#c5a4ff",
        "C++",
        "Wren",
    ),
    (
        "java",
        "Java",
        "Automation City",
        "Program signal controllers to reconnect a city suspended above the clouds.",
        "Meridian Line",
        "#72ded0",
        "JV",
        "Aster",
    ),
    (
        "javascript",
        "JavaScript",
        "Interactive World",
        "Wake the neon garden by dispatching events to its sleeping lanterns.",
        "Pulse Garden",
        "#f6a0d6",
        "JS",
        "Echo",
    ),
    (
        "sql",
        "SQL",
        "Database Detective",
        "Follow a missing shipment through the records of the night archive.",
        "Night Archive",
        "#92b9ff",
        "SQL",
        "Mira",
    ),
]
WORLDS = [
    dict(
        zip(
            (
                "id",
                "language",
                "name",
                "description",
                "region",
                "color",
                "badge",
                "guide",
            ),
            w,
        )
    )
    for w in WORLDS
]


# A complete program is stored for teacher explanations and executable curriculum tests.
def wrap(lang, body):
    lines = body.splitlines()
    if lang in ("python", "javascript", "sql"):
        return body + "\n"
    tabs = "\n".join("    " + line for line in lines)
    if lang == "c":
        return (
            "#include <stdio.h>\n\nint main(void) {\n" + tabs + "\n    return 0;\n}\n"
        )
    if lang == "cpp":
        return "#include <iostream>\n\nint main() {\n" + tabs + "\n    return 0;\n}\n"
    return (
        "public class Main {\n    public static void main(String[] args) {\n"
        + "\n".join("    " + line for line in tabs.splitlines())
        + "\n    }\n}\n"
    )


MISSIONS = {}


def add(
    lang,
    title,
    concept,
    story,
    instructions,
    explanation,
    analogy,
    example,
    starter,
    solution,
    scene,
    hidden=None,
    mistake="",
    hints=None,
    tier="Beginner",
):
    n = 1 + sum(m["world"] == lang for m in MISSIONS.values())
    mid = f"{lang}-{n}"
    MISSIONS[mid] = dict(
        id=mid,
        version=1,
        world=lang,
        number=n,
        title=title,
        concept=concept,
        tier=tier,
        story=story,
        instructions=instructions,
        explanation=explanation,
        analogy=analogy,
        example=example,
        starter=wrap(lang, starter),
        solution=wrap(lang, solution),
        scene=scene,
        hidden=hidden or [],
        mistake=mistake,
        hints=hints or [explanation, example],
        xp=40 + 10 * n,
        published=True,
        prerequisite=f"{lang}-{n - 1}" if n > 1 else None,
    )
    return MISSIONS[mid]


def trail(tiles):
    return {"kind": "trail", "tiles": tiles}


add(
    "python",
    "First transmission",
    "Output and strings",
    "Pip's radio is quiet. Send a movement command to wake the rover and reach the first beacon.",
    "Print EAST on its own line. Pip moves one tile east for each EAST message.",
    "print() sends a value to the console. Quotation marks tell Python that EAST is text.",
    "A printed command works like a message sent to a walkie-talkie.",
    'print("NORTH")',
    '# Send Pip to the beacon\nprint("")',
    'print("EAST")',
    trail(["#####", "#SG.#", "#####"]),
    mistake="Write the direction in quotes and use uppercase letters.",
)
add(
    "python",
    "River crossing",
    "Ordered instructions",
    "The bridge bends around a fallen tree. Pip needs directions in travel order.",
    "Move east twice, then south once to the beacon. Print each direction on a separate line.",
    "Python executes statements from top to bottom.",
    "Directions written on separate cue cards are read in sequence.",
    'print("SOUTH")\nprint("EAST")',
    'print("EAST")\n# Continue the route',
    'print("EAST")\nprint("EAST")\nprint("SOUTH")',
    trail(["######", "#S..##", "###G##", "######"]),
    mistake="Trace each move from Pip's most recent position.",
)
add(
    "python",
    "Crystal courier",
    "Variables",
    "A crystal sample is waiting at the field station.",
    "Move east, print COLLECT on the crystal tile, then move east to the beacon. Store the direction in a variable.",
    "Assign text to a name with = and print the name whenever you need its value.",
    "A labelled drawer lets you retrieve the same item twice.",
    'turn = "SOUTH"\nprint(turn)',
    'direction = "EAST"\nprint(direction)\n# Pick up the crystal and finish',
    'direction = "EAST"\nprint(direction)\nprint("COLLECT")\nprint(direction)',
    trail(["#####", "#S*G#", "#####"]),
    mistake="Printing a variable name in quotes prints the name itself.",
)
add(
    "python",
    "The long canopy",
    "Counted loops",
    "The survey crew moved the beacon. Its distance arrives on the radio before each run.",
    "Read the distance with int(input()). Print EAST that many times. The assessment changes the distance.",
    "range(n) produces n iterations. Indent the action inside the loop.",
    "Repeat a single footstep for each mark on a measuring tape.",
    'for step in range(2):\n    print("NORTH")',
    "distance = int(input())\n# Repeat the move for every tile",
    'distance = int(input())\nfor step in range(distance):\n    print("EAST")',
    {**trail(["#######", "#S...G#", "#######"]), "input": "4"},
    [{**trail(["#####", "#S.G#", "#####"]), "input": "2"}],
    mistake="range(distance + 1) goes one tile too far.",
)
add(
    "python",
    "Fork in the trail",
    "Conditional branches",
    "Two survey paths share a radio channel. The beacon broadcasts which path is clear.",
    "Read the route. If it is upper, send NORTH. Otherwise send SOUTH.",
    "An if comparison chooses one block. else handles the other choice.",
    "A signpost points to one of two paths.",
    'if route == "upper":\n    print("NORTH")',
    "route = input()\n# Choose the open path",
    'route = input()\nif route == "upper":\n    print("NORTH")\nelse:\n    print("SOUTH")',
    {**trail(["###", "#G#", "#S#", "###"]), "input": "upper"},
    [{**trail(["###", "#S#", "#G#", "###"]), "input": "lower"}],
    mistake="Use == to compare two values.",
)


def bank(kind, target, **extras):
    return {"kind": kind, "target": target, **extras}


add(
    "c",
    "Cold boot",
    "Standard output",
    "The first memory cell lost its initialization value.",
    "Send WRITE 0 7 using printf. WRITE takes a zero-based address and an integer value.",
    "printf writes the characters inside a string. A newline ends each command.",
    "A memory cell is a numbered locker for a value.",
    'printf("WRITE 1 9\\n");',
    'printf("WRITE 0 0\\n");',
    'printf("WRITE 0 7\\n");',
    bank("memory", [7, 0, 0, 0]),
    mistake="The first cell's address is zero.",
)
add(
    "c",
    "Address register",
    "Integer variables",
    "A diagnostic tag belongs in the third cell.",
    "Declare an integer containing 12 and write its value to address 2 using %d.",
    "An int variable holds a whole number. %d formats its value inside a message.",
    "The label on a parts bin stays the same as its contents change.",
    'int tag = 9;\nprintf("WRITE 1 %d\\n", tag);',
    "int tag = 12;\n// Write tag to address 2",
    'int tag = 12;\nprintf("WRITE 2 %d\\n", tag);',
    bank("memory", [0, 0, 12, 0]),
    mistake="Pass the variable after the format string.",
)
add(
    "c",
    "Double buffer",
    "Integer arithmetic",
    "A buffer reserves two cells for each incoming packet.",
    "Read the packet count with scanf and write twice the count to cell 1.",
    "Multiplication uses *. scanf stores an input integer at the address supplied by &.",
    "Two trays per parcel means twice as many trays as parcels.",
    'int n;\nscanf("%d", &n);',
    'int packets;\nscanf("%d", &packets);\n// Calculate the buffer size',
    'int packets;\nscanf("%d", &packets);\nprintf("WRITE 1 %d\\n", packets * 2);',
    bank("memory", [0, 6, 0, 0], input="3"),
    [bank("memory", [0, 10, 0, 0], input="5")],
    mistake="Double the packet count, not the cell address.",
)
add(
    "c",
    "Sweep the bank",
    "For loops",
    "Four adjacent cells need unique diagnostic tags.",
    "Write 1, 2, 3 and 4 to addresses 0 through 3 in order.",
    "A for loop initializes a counter, tests a condition and increments after each pass.",
    "An inspector walks down a row of lockers and labels each one.",
    "for (int i = 0; i < 4; i++) { /* use i */ }",
    "// Loop over four addresses",
    'for (int i = 0; i < 4; i++) {\n    printf("WRITE %d %d\\n", i, i + 1);\n}',
    bank("memory", [1, 2, 3, 4]),
    mistake="Address 4 is outside the bank.",
)

add(
    "cpp",
    "Lay the foundation",
    "Stream output",
    "Wren needs one timber hut to shelter the builders.",
    "Send BUILD 0 HUT with std::cout. Each hut costs one timber.",
    "The << operator sends a value to the output stream.",
    "Think of a stream as a conveyor belt carrying orders to the crew.",
    'std::cout << "BUILD 1 HUT\\n";',
    'std::cout << "BUILD ";',
    'std::cout << "BUILD 0 HUT\\n";',
    bank("kingdom", ["HUT", "—", "—"], wood=1),
    mistake="Separate the command, plot and structure with spaces.",
)
add(
    "cpp",
    "The watchtower",
    "Named values",
    "A watchtower overlooking the eastern road will protect the caravan.",
    "Use an integer plot variable with value 2. Order a TOWER on that plot. A tower costs two timber.",
    "A stream can combine text and integers using consecutive << operators.",
    "A builder fills a blank space on a work order with the plot number.",
    'int plot = 1;\nstd::cout << "BUILD " << plot << " HUT\\n";',
    "int plot = 2;\n// Issue the tower order",
    'int plot = 2;\nstd::cout << "BUILD " << plot << " TOWER\\n";',
    bank("kingdom", ["—", "—", "TOWER"], wood=2),
    mistake="Keep the space before TOWER.",
)
add(
    "cpp",
    "Caravan orders",
    "Stream input",
    "The caravan chooses a different destination on each journey.",
    "Read the plot number with std::cin and build a MILL there. A mill costs three timber.",
    "The >> operator reads into a variable from standard input.",
    "A dispatcher receives the destination before sending a truck.",
    "int destination;\nstd::cin >> destination;",
    "int plot;\nstd::cin >> plot;\n// Build the mill",
    'int plot;\nstd::cin >> plot;\nstd::cout << "BUILD " << plot << " MILL\\n";',
    bank("kingdom", ["—", "MILL", "—"], wood=3, input="1"),
    [bank("kingdom", ["MILL", "—", "—"], wood=3, input="0")],
    mistake="Use the received plot instead of a fixed number.",
)
add(
    "cpp",
    "Market district",
    "Construction loops",
    "Three families are waiting for homes along the road.",
    "Build a hut on each of the three plots with a loop.",
    "The loop counter can serve as the current plot number.",
    "Follow one blueprint for a row of homes.",
    "for (int plot = 0; plot < 3; plot++) { /* order a building */ }",
    "// Build three huts",
    'for (int plot = 0; plot < 3; plot++) {\n    std::cout << "BUILD " << plot << " HUT\\n";\n}',
    bank("kingdom", ["HUT"] * 3, wood=3),
    mistake="Each occupied plot can hold only one building.",
)

add(
    "java",
    "First departure",
    "Printing messages",
    "Aster's first tram is waiting at the platform.",
    "Print SIGNAL 0 GREEN to open the first signal. Other signals must stay RED.",
    "System.out.println sends one complete line to standard output.",
    "A signal operator sends one instruction over the radio.",
    'System.out.println("SIGNAL 1 GREEN");',
    'System.out.println("");',
    'System.out.println("SIGNAL 0 GREEN");',
    bank("city", ["GREEN", "RED", "RED"]),
    mistake="Java string literals use double quotes.",
)
add(
    "java",
    "Platform dispatch",
    "String concatenation",
    "A train has been rerouted to the third platform.",
    "Create an int for platform 2 and join it into a SIGNAL command.",
    "The + operator appends the value of an integer to a string.",
    "Put the station number between the two printed parts of a ticket.",
    'int stop = 1;\nSystem.out.println("SIGNAL " + stop + " GREEN");',
    "int platform = 2;\n// Send the signal",
    'int platform = 2;\nSystem.out.println("SIGNAL " + platform + " GREEN");',
    bank("city", ["RED", "RED", "GREEN"]),
    mistake="Leave a space on each side of the number.",
)
add(
    "java",
    "Priority junction",
    "If and else",
    "The command-line argument reports how many passengers are waiting.",
    "Read args[0] as an integer. Set signal 1 to GREEN if demand is at least 3, or AMBER otherwise.",
    "Integer.parseInt converts text into a whole number. >= checks the minimum.",
    "A dispatcher opens a larger gate when a queue reaches a threshold.",
    "int demand = Integer.parseInt(args[0]);",
    "int demand = Integer.parseInt(args[0]);\n// Select the signal color",
    'int demand = Integer.parseInt(args[0]);\nif (demand >= 3) {\n    System.out.println("SIGNAL 1 GREEN");\n} else {\n    System.out.println("SIGNAL 1 AMBER");\n}',
    bank("city", ["RED", "GREEN", "RED"], input="4"),
    [bank("city", ["RED", "AMBER", "RED"], input="2")],
    mistake="A demand of exactly 3 qualifies for GREEN.",
)
add(
    "java",
    "Night service",
    "Loops and counters",
    "The last three trains need a clear line home.",
    "Use a loop to switch signals 0, 1 and 2 to GREEN.",
    "A for loop repeats the same message with a different signal index.",
    "The operator walks the platform list from first to last.",
    "for (int i = 0; i < 3; i++) { /* send one signal */ }",
    "// Loop through the signals",
    'for (int i = 0; i < 3; i++) {\n    System.out.println("SIGNAL " + i + " GREEN");\n}',
    bank("city", ["GREEN"] * 3),
    mistake="Stop before i reaches 3.",
)

add(
    "javascript",
    "Light the garden",
    "Console events",
    "Echo found a sleeping lantern beside the portal.",
    "Log TOGGLE 0 to switch on the first lantern. Toggling twice switches it off again.",
    "console.log emits a line of text that the garden reads as an event.",
    "A toggle works like a light switch.",
    'console.log("TOGGLE 1");',
    'console.log("");',
    'console.log("TOGGLE 0");',
    bank("garden", [1, 0, 0, 0]),
    mistake="Use uppercase for the event name.",
)
add(
    "javascript",
    "Echo chamber",
    "Constants and interpolation",
    "A lantern at the back of the garden marks a hidden passage.",
    "Store 3 in a constant and log TOGGLE followed by that index.",
    "A template literal inserts a value using a dollar sign and braces inside backticks.",
    "A reusable event ticket has a space for the seat number.",
    "const i = 2;\nconsole.log(\u0060TOGGLE \u0024{i}\u0060);",
    "const lantern = 3;\n// Send the event",
    "const lantern = 3;\nconsole.log(\u0060TOGGLE \u0024{lantern}\u0060);",
    bank("garden", [0, 0, 0, 1]),
    mistake="Use backticks for interpolation.",
)
add(
    "javascript",
    "Lantern chain",
    "Arrays and iteration",
    "The garden keeper sends an array of dormant lantern IDs.",
    "Parse the JSON in input and use for...of to toggle each index.",
    "An array is an ordered collection. for...of visits each value in turn.",
    "Walk down a delivery list and visit only the stops it names.",
    "const ids = JSON.parse(input);\nfor (const id of ids) { console.log(id); }",
    "const ids = JSON.parse(input);\n// Visit the lantern IDs",
    'const ids = JSON.parse(input);\nfor (const id of ids) {\n  console.log("TOGGLE " + id);\n}',
    bank("garden", [1, 0, 1, 0], input="[0,2]"),
    [bank("garden", [0, 1, 0, 1], input="[1,3]")],
    mistake="Iterate over the values with of.",
)
add(
    "javascript",
    "Portal circuit",
    "Functions",
    "Two lanterns form the portal circuit. Both need the same wake-up event.",
    "Define a function that toggles a lantern. Call it for lanterns 1 and 2.",
    "A parameter names the value passed to a reusable block of code.",
    "A light controller accepts a different switch number every time it runs.",
    "function show(id) { console.log(id); }\nshow(2);",
    "function light(id) {\n  // Send an event for id\n}\nlight(1);\nlight(2);",
    'function light(id) {\n  console.log("TOGGLE " + id);\n}\nlight(1);\nlight(2);',
    bank("garden", [0, 1, 1, 0]),
    mistake="Defining a function does not call it.",
)

RECORDS = [
    [1, "Amber", "dock", 2],
    [2, "Lumen", "tower", 5],
    [3, "Nova", "dock", 7],
    [4, "Iris", "vault", 4],
]
OTHER = [
    [9, "Kite", "vault", 8],
    [6, "Eddy", "dock", 3],
    [7, "Sol", "tower", 6],
    [8, "Fern", "dock", 1],
]


def case(query, rows):
    return {
        "kind": "archive",
        "columns": ["id", "courier", "sector", "parcels"],
        "records": rows,
        "query": query,
    }


for title, concept, story, goal, explain, analogy, example, starter, query, mistake in [
    (
        "Open the ledger",
        "SELECT and FROM",
        "Mira needs the names on the shipment ledger.",
        "Return only the courier column from shipments, in ledger order.",
        "SELECT names the columns to return. FROM names the table.",
        "Choose a single column from a paper ledger.",
        "SELECT sector FROM shipments;",
        "SELECT * FROM shipments;",
        "SELECT courier FROM shipments ORDER BY id;",
        "* returns every column. Use ORDER BY id for ledger order.",
    ),
    (
        "Dock witnesses",
        "Filtering rows",
        "Only couriers at the dock witnessed the missing shipment.",
        "Return courier names from the dock, ordered by id.",
        "WHERE keeps rows that satisfy its condition.",
        "Filter a stack of witness cards by location.",
        "SELECT id FROM shipments WHERE sector = 'vault';",
        "SELECT courier FROM shipments\n-- Filter the witnesses",
        "SELECT courier FROM shipments WHERE sector = 'dock' ORDER BY id;",
        "Use single quotes around the sector name.",
    ),
    (
        "Heavy cargo",
        "Sorting and limits",
        "Find the courier who carried the largest load.",
        "Return the courier and parcels for the largest shipment. Break ties by lowest id.",
        "ORDER BY ... DESC puts larger numbers first. LIMIT 1 keeps the first row.",
        "Sort parcel tickets by weight and pick the top ticket.",
        "SELECT id FROM shipments ORDER BY parcels DESC LIMIT 1;",
        "SELECT courier, parcels FROM shipments\n-- Rank the loads",
        "SELECT courier, parcels FROM shipments ORDER BY parcels DESC, id LIMIT 1;",
        "Without DESC the smallest shipment comes first.",
    ),
    (
        "Sector totals",
        "Grouped aggregation",
        "The archive needs a parcel total for every sector.",
        "Return sector and SUM(parcels), grouped by sector and sorted alphabetically.",
        "GROUP BY forms one group per sector. SUM totals the parcels inside each group.",
        "Use a separate tally sheet for each neighborhood.",
        "SELECT sector, COUNT(*) FROM shipments GROUP BY sector;",
        "SELECT sector, SUM(parcels) FROM shipments\n-- Group and order the results",
        "SELECT sector, SUM(parcels) FROM shipments GROUP BY sector ORDER BY sector;",
        "COUNT counts rows. SUM adds their parcel values.",
    ),
]:
    add(
        "sql",
        title,
        concept,
        story,
        goal,
        explain,
        analogy,
        example,
        starter,
        query,
        case(query, RECORDS),
        [case(query, OTHER)],
        mistake,
    )

from .fieldwork import seed as seed_fieldwork

seed_fieldwork(add, trail, bank, case, RECORDS, OTHER)
from .repairs import seed as seed_repairs

seed_repairs(add, trail, bank, case, RECORDS, OTHER)
from .mastery import seed as seed_mastery

seed_mastery(add, trail, bank, case, RECORDS, OTHER)
from .expansion import seed as seed_expansion

seed_expansion(add, trail, bank, case, RECORDS, OTHER)


def public_mission(m):
    result = deepcopy({k: v for k, v in m.items() if k not in ("hidden", "solution")})
    result["scene"].pop("query", None)
    return result
