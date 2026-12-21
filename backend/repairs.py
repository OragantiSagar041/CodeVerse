"""One deliberately faulty program per world follows each fieldwork chapter."""


def seed(add, trail, bank, case, records, other):
    add(
        "python",
        "One step too far",
        "Debugging a loop boundary",
        "Pip's navigation program reaches the beacon and then hits a wall.",
        "Repair the loop so the rover travels exactly the supplied distance.",
        "range stops before its upper bound. Trace the number of EAST messages against the distance.",
        "Taking an extra step past the last flag leaves the marked trail.",
        "list(range(3))  # [0, 1, 2]",
        "distance = int(input())\nfor step in range(distance + 1):\n    robot.move_forward()",
        "distance = int(input())\nfor step in range(distance):\n    robot.move_forward()",
        {**trail(["######", "#S..G#", "######"]), "input": "3"},
        [{**trail(["####", "#SG#", "####"]), "input": "1"}],
        mistake="Count the moves, not the tiles including the start.",
    )
    add(
        "c",
        "The swapped leads",
        "Debugging argument order",
        "The probe reads the right measurement, but the bus reports an invalid address.",
        "Repair the WRITE statement to put the incoming measurement in address 2.",
        "printf consumes integer arguments in the order of the format placeholders.",
        "Swapping a street number with a parcel count sends a truck to the wrong place.",
        'printf("WRITE %d %d\\n", address, value);',
        'int value;\nscanf("%d", &value);\nint address = 2;\nprintf("WRITE %d %d\\n", value, address);',
        'int value;\nscanf("%d", &value);\nint address = 2;\nprintf("WRITE %d %d\\n", address, value);',
        bank("memory", [0, 0, 9, 0], input="9"),
        [bank("memory", [0, 0, 11, 0], input="11")],
        mistake="The address is the first numeric argument.",
    )
    add(
        "cpp",
        "An empty plot",
        "Debugging index origins",
        "The crew is leaving the first plot empty before running out of land.",
        "Repair the starting index and stop condition to build three huts on plots 0 through 2.",
        "Three zero-based plots have indices 0, 1 and 2. Trace the first and last index.",
        "Seat labels start at zero on this row.",
        "for (int i = 0; i < count; i++) { /* visit plot */ }",
        'for (int i = 1; i <= 3; i++) {\n    std::cout << "BUILD " << i << " HUT\\n";\n}',
        'for (int i = 0; i < 3; i++) {\n    std::cout << "BUILD " << i << " HUT\\n";\n}',
        bank("kingdom", ["HUT", "HUT", "HUT"], wood=3),
        mistake="Index 3 is outside a three-plot map.",
    )
    add(
        "java",
        "The missing boundary",
        "Debugging a threshold",
        "The junction sends a group of exactly three passengers to the wrong signal.",
        "Set signal 0 to GREEN for at least three passengers and AMBER for smaller groups.",
        "A strict greater-than comparison excludes the threshold itself.",
        "A ticket marked ages three and above also includes a three-year-old.",
        "boolean enough = count >= 3;",
        'int count = Integer.parseInt(args[0]);\nif (count > 3) {\n    System.out.println("SIGNAL 0 GREEN");\n} else {\n    System.out.println("SIGNAL 0 AMBER");\n}',
        'int count = Integer.parseInt(args[0]);\nif (count >= 3) {\n    System.out.println("SIGNAL 0 GREEN");\n} else {\n    System.out.println("SIGNAL 0 AMBER");\n}',
        bank("city", ["GREEN", "RED", "RED"], input="3"),
        [bank("city", ["AMBER", "RED", "RED"], input="2")],
        mistake="Check the case exactly at the threshold.",
    )
    add(
        "javascript",
        "Wrong addresses",
        "Debugging array iteration",
        "A controller visits list positions instead of the lantern IDs stored there.",
        "Repair the loop to toggle every ID in the supplied list.",
        "for...in visits property names. for...of visits array values.",
        "Use the destination printed on a ticket, rather than its position in a stack.",
        "for (const value of values) { console.log(value); }",
        'const ids = JSON.parse(input);\nfor (const id in ids) {\n  console.log("TOGGLE " + id);\n}',
        'const ids = JSON.parse(input);\nfor (const id of ids) {\n  console.log("TOGGLE " + id);\n}',
        bank("garden", [0, 1, 0, 1], input="[3,1]"),
        [bank("garden", [0, 0, 1, 0], input="[2]")],
        mistake="Look at the difference between the index and the ID.",
    )
    query = (
        "SELECT sector, SUM(parcels) FROM shipments GROUP BY sector ORDER BY sector;"
    )
    add(
        "sql",
        "The short count",
        "Debugging an aggregate",
        "A discrepancy in the sector report shows the number of manifests instead of parcels.",
        "Repair the report to return the total parcels in each sector in alphabetical order.",
        "COUNT returns a number of rows. SUM adds the numeric values within those rows.",
        "Three boxes can contain more than three parcels.",
        "SELECT SUM(parcels) FROM shipments;",
        "SELECT sector, COUNT(parcels) FROM shipments GROUP BY sector ORDER BY sector;",
        query,
        case(query, records),
        [case(query, other)],
        mistake="Change the aggregate while preserving each sector group.",
    )
