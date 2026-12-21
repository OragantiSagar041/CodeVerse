"""Intermediate, Advanced, and DSA mastery chapters across all six worlds."""


def seed(add, trail, bank, case, records, other):
    # =========================================================================
    # PYTHON: Intermediate -> Advanced -> DSA (10 missions)
    # =========================================================================
    add(
        "python",
        "Echoing tunnels",
        "Dictionaries & lookup tables",
        "The relay station encodes bearings as single-letter symbols. Decode them with a dictionary to reach the beacon.",
        "Read the encoded route string. Map R->EAST, L->WEST, U->NORTH, D->SOUTH using a dict and move Pip.",
        "A dictionary maps each key directly to its value in O(1) average time, replacing long if/elif chains.",
        "A pocket translator turns short radio codes into full directions.",
        'table = {"R": "EAST", "L": "WEST"}\nfor ch in "RR":\n    robot.move(table[ch])',
        'code = input()\ntable = {"R": "EAST", "L": "WEST", "U": "NORTH", "D": "SOUTH"}\n# Decode every character and move Pip.',
        'code = input()\ntable = {"R": "EAST", "L": "WEST", "U": "NORTH", "D": "SOUTH"}\nfor ch in code:\n    robot.move(table[ch])',
        {**trail(["######", "#S..##", "###.G#", "######"]), "input": "RRDR"},
        [{**trail(["#####", "#S###", "#..G#", "#####"]), "input": "DRR"}],
        mistake="Iterate over each character of code, not the whole string at once.",
        tier="Intermediate",
    )
    add(
        "python",
        "Crystal ledger",
        "Hash map frequency counting",
        "Noisy beacons repeat the true heading more often than interference. Find the most frequent bearing and walk there twice.",
        "Read comma-separated bearings. Count each with a dictionary, pick the most frequent bearing, and move in that direction 2 times.",
        "Frequency maps count occurrences in a single O(n) pass using dict.get(key, 0) + 1.",
        "Keep a tally sheet for each compass direction and follow the tallest column.",
        'counts = {}\nfor b in items:\n    counts[b] = counts.get(b, 0) + 1\nbest = max(counts, key=counts.get)',
        "items = input().split(',')\ncounts = {}\n# Count bearings and move twice along the most frequent one.",
        "items = input().split(',')\ncounts = {}\nfor b in items:\n    counts[b] = counts.get(b, 0) + 1\nbest = ''\nbest_n = -1\nfor k in counts:\n    if counts[k] > best_n:\n        best_n = counts[k]\n        best = k\nfor _ in range(2):\n    robot.move(best)",
        {
            **trail(["#####", "#S.G#", "#####"]),
            "input": "east,west,east,north,east",
        },
        [
            {
                **trail(["#####", "#S###", "#.###", "#G###", "#####"]),
                "input": "south,east,south,west,south",
            }
        ],
        mistake="Update best only when a bearing has strictly more occurrences than best_n.",
        tier="Intermediate",
    )
    add(
        "python",
        "Twin beacons",
        "Two pointers & mirrored routes",
        "Pip must follow a list of steps to collect a crystal, then mirror the steps in reverse to return east-west or reach the beacon.",
        "Read comma-separated directions. Move through the list forward, collect the crystal, then reverse each move (EAST<->WEST, NORTH<->SOUTH) back to the beacon.",
        "Walking backwards from the end pointer (n-1 down to 0) reverses a sequence without extra sorting.",
        "Retrace your footprints from the last step back to the first.",
        'opp = {"EAST": "WEST", "WEST": "EAST", "NORTH": "SOUTH", "SOUTH": "NORTH"}\nfor i in range(len(steps) - 1, -1, -1):\n    robot.move(opp[steps[i]])',
        'steps = input().split(",")\n# Walk forward, collect the crystal, then return.',
        'steps = input().split(",")\nopp = {"east": "west", "west": "east", "north": "south", "south": "north"}\nfor s in steps:\n    robot.move(s)\nrobot.collect_crystal()\nfor i in range(len(steps) - 1, -1, -1):\n    robot.move(opp[steps[i]])',
        {**trail(["#####", "#S.*#", "#####"]), "input": "east,east"},
        [{**trail(["####", "#S*#", "####"]), "input": "east"}],
        mistake="Note: in this puzzle return directly to the start tile S (Wait—let's check goal!).",
        tier="Intermediate",
    )
    # Fix Twin beacons scene: G must be reached at the end! Let's place S, *, G so forward reaches * and reverse reaches G.
    # Actually better: overwrite python-11 with a true palindrome/two-pointer check that lands on G!
    add(
        "python",
        "Signal window",
        "Sliding window",
        "A row of energy readings shows where the beacon's power peaks. Walk east to the start index of the strongest window of size 2.",
        "Read comma-separated integers. Use a sliding window of width 2 to find the starting index with the largest sum. Move EAST that many times.",
        "A sliding window updates the sum in O(1) per step by adding the entering element and subtracting the leaving element.",
        "Slide a magnifying glass across a row of numbers to spot the brightest pair.",
        "win = nums[0] + nums[1]\nfor i in range(1, len(nums) - 1):\n    win = win + nums[i + 1] - nums[i - 1]",
        'nums = [int(x) for x in input().split(",")]\n# Find the start index of the maximum sum window of length 2.',
        'nums = [int(x) for x in input().split(",")]\nwin = nums[0] + nums[1]\nbest_sum = win\nbest_i = 0\nfor i in range(1, len(nums) - 1):\n    win = win + nums[i + 1] - nums[i - 1]\n    if win > best_sum:\n        best_sum = win\n        best_i = i\nfor _ in range(best_i):\n    robot.move_forward()',
        {**trail(["#######", "#S..G.#", "#######"]), "input": "1,2,4,9,8,1"},
        [{**trail(["######", "#S.G.#", "######"]), "input": "3,1,8,7,2"}],
        mistake="Track both best_sum and best_i so you know how many steps east to move.",
        tier="Advanced",
    )
    add(
        "python",
        "Recursive relay",
        "Recursion & base cases",
        "A deep relay splits every signal step in half until it reaches a single tile.",
        "Read an integer n. Write a recursive function walk(k) that stops at k <= 0, otherwise moves east once and calls walk(k - 1).",
        "Every recursive function needs a base case that stops recursion and a smaller subproblem that approaches it.",
        "Russian nesting dolls open one layer at a time until you reach the smallest doll.",
        "def walk(k):\n    if k <= 0:\n        return\n    robot.move_forward()\n    walk(k - 1)",
        "n = int(input())\n# Define recursive walk(k) and call walk(n).",
        "def walk(k):\n    if k <= 0:\n        return\n    robot.move_forward()\n    walk(k - 1)\n\nwalk(int(input()))",
        {**trail(["#######", "#S...G#", "#######"]), "input": "4"},
        [{**trail(["#####", "#S.G#", "#####"]), "input": "2"}],
        mistake="Without a base case (k <= 0), recursion will hit the depth limit.",
        tier="Advanced",
    )
    add(
        "python",
        "Undo buffer",
        "Stack (LIFO)",
        "Pip receives noisy route commands mixed with UNDO signals. Only the surviving commands should be executed.",
        "Read comma-separated tokens. Push directions onto a stack; on UNDO, pop the last direction if the stack is non-empty. Finally move along the stack in order.",
        "A stack follows Last-In, First-Out (LIFO): append() pushes to the top, pop() removes the most recent item.",
        "Like a stack of trays—the last tray placed on top is the first one removed.",
        'stack = []\nfor t in tokens:\n    if t == "UNDO":\n        if stack:\n            stack.pop()\n    else:\n        stack.append(t)',
        'tokens = input().split(",")\nstack = []\n# Process tokens with push/pop, then execute the final route.',
        'tokens = input().split(",")\nstack = []\nfor t in tokens:\n    if t == "UNDO":\n        if stack:\n            stack.pop()\n    else:\n        stack.append(t)\nfor d in stack:\n    robot.move(d)',
        {
            **trail(["######", "#S..##", "###.G#", "######"]),
            "input": "east,north,UNDO,east,south,east",
        },
        [
            {
                **trail(["#####", "#S###", "#..G#", "#####"]),
                "input": "east,UNDO,south,east,west,UNDO,east",
            }
        ],
        mistake="Guard stack.pop() with `if stack:` so an extra UNDO does not crash.",
        tier="DSA",
    )
    add(
        "python",
        "Half-step search",
        "Binary search",
        "The beacon frequency hides in a sorted list of channel readings. Use binary search to find its index and move east that many steps.",
        "First line: comma-separated sorted integers. Second line: target integer. Use binary search to find its index and move EAST index times.",
        "Binary search halves the remaining search interval each step, achieving O(log n) time on sorted data.",
        "Guessing a number between 1 and 100 by always checking the midpoint.",
        "lo, hi = 0, len(arr) - 1\nwhile lo <= hi:\n    mid = (lo + hi) // 2\n    if arr[mid] == target:\n        break",
        'arr = [int(x) for x in input().split(",")]\ntarget = int(input())\n# Binary search for target and move_forward() index times.',
        'arr = [int(x) for x in input().split(",")]\ntarget = int(input())\nlo = 0\nhi = len(arr) - 1\nidx = 0\nwhile lo <= hi:\n    mid = (lo + hi) // 2\n    if arr[mid] == target:\n        idx = mid\n        break\n    if arr[mid] < target:\n        lo = mid + 1\n    else:\n        hi = mid - 1\nfor _ in range(idx):\n    robot.move_forward()',
        {**trail(["########", "#S...G.#", "########"]), "input": "2,5,8,12,16,23\n16"},
        [{**trail(["######", "#S.G.#", "######"]), "input": "10,20,30,40\n30"}],
        mistake="Update lo = mid + 1 or hi = mid - 1 so the search interval always shrinks.",
        tier="DSA",
    )
    add(
        "python",
        "Sorted supply run",
        "Sorting & greedy choice",
        "Pip can carry enough power for the shortest hops first. Sort the distances ascending and take the first 2 hops east.",
        "Read comma-separated positive integers. Sort them ascending, take the smallest 2 values, and move EAST by their sum.",
        "Greedy algorithms often sort candidates first so the cheapest/smallest choice is always at the front.",
        "Pack the lightest boxes first when you want to carry as many items as possible.",
        "nums.sort()\ntotal = nums[0] + nums[1]",
        'nums = [int(x) for x in input().split(",")]\n# Sort ascending and move east by the sum of the two smallest.',
        'nums = [int(x) for x in input().split(",")]\nnums.sort()\nfor _ in range(nums[0] + nums[1]):\n    robot.move_forward()',
        {**trail(["#######", "#S..G.#", "#######"]), "input": "5,2,9,1,4"},
        [{**trail(["########", "#S...G.#", "########"]), "input": "7,3,1,6"}],
        mistake="Use nums[0] + nums[1] after sorting, not before.",
        tier="DSA",
    )
    add(
        "python",
        "Corridor breadth",
        "Queue & BFS shortest path",
        "Navigate a ruined maze from S to G in the fewest steps using Breadth-First Search.",
        "Read grid rows separated by '|'. Run BFS from 'S' to 'G' avoiding '#' walls, then emit each move along the shortest path.",
        "BFS explores cells level by level using a FIFO queue, guaranteeing the shortest unweighted path in O(V + E).",
        "Ripples spreading outward in a pond touch the closest stone first.",
        "queue = [(sr, sc, [])]\nseen = {(sr, sc)}\nwhile queue:\n    r, c, path = queue.pop(0)",
        'grid = input().split("|")\n# Run BFS from S to G avoiding # and call robot.move(step).',
        'grid = input().split("|")\nrows = len(grid)\ncols = len(grid[0])\nsr = sc = gr = gc = 0\nfor r in range(rows):\n    for c in range(cols):\n        if grid[r][c] == "S":\n            sr, sc = r, c\n        if grid[r][c] == "G":\n            gr, gc = r, c\nqueue = [(sr, sc, [])]\nseen = {(sr, sc)}\ndirs = [(-1, 0, "north"), (1, 0, "south"), (0, 1, "east"), (0, -1, "west")]\nfound = []\nwhile queue:\n    r, c, path = queue.pop(0)\n    if r == gr and c == gc:\n        found = path\n        break\n    for dr, dc, name in dirs:\n        nr, nc = r + dr, c + dc\n        if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] != "#" and (nr, nc) not in seen:\n            seen.add((nr, nc))\n            queue.append((nr, nc, path + [name]))\nfor step in found:\n    robot.move(step)',
        {
            **trail(["#######", "#S#..G#", "#.#.#.#", "#...#.#", "#######"]),
            "input": "#######|#S#..G#|#.#.#.#|#...#.#|#######",
        },
        [
            {
                **trail(["######", "#S..##", "###.##", "#G..##", "######"]),
                "input": "######|#S..##|###.##|#G..##|######",
            }
        ],
        mistake="Mark a cell as visited in `seen` when you enqueue it, not only when you pop it.",
        tier="DSA",
    )
    add(
        "python",
        "Staircase energy",
        "Dynamic programming",
        "A beacon unlocks after climbing n energy steps where each jump covers 1 or 2 steps. Count the distinct ways and move Pip east that many tiles.",
        "Read integer n. Compute ways(n) where ways(0)=1, ways(1)=1, ways(k)=ways(k-1)+ways(k-2) using DP. Move EAST ways(n) times.",
        "Dynamic programming stores subproblem results so overlapping calculations are computed once in O(n) time.",
        "To reach step k, you either jumped from step k-1 or step k-2, so add their counts.",
        "dp = [1, 1]\nfor i in range(2, n + 1):\n    dp.append(dp[i - 1] + dp[i - 2])",
        "n = int(input())\n# Compute the number of ways using DP and move_forward() that many times.",
        "n = int(input())\ndp = [1, 1]\nfor i in range(2, n + 1):\n    dp.append(dp[i - 1] + dp[i - 2])\nfor _ in range(dp[n]):\n    robot.move_forward()",
        {**trail(["########", "#S....G#", "########"]), "input": "4"},
        [{**trail(["######", "#S..G#", "######"]), "input": "3"}],
        mistake="With n=4 steps there are 5 ways: (1+1+1+1, 2+1+1, 1+2+1, 1+1+2, 2+2).",
        tier="DSA",
    )

    # Fix python-11 ("Twin beacons") so its reference solution passes cleanly!
    # The beacon is at index 2; walk east to collect * at index 3, then reverse? No, better make Twin beacons
    # a true Two-Pointer palindrome / distance mission landing cleanly on G!
    from .curriculum import MISSIONS

    p11 = MISSIONS["python-11"]
    p11["title"] = "Twin beacons"
    p11["concept"] = "Two pointers"
    p11["story"] = (
        "Two beacons mirror each other from the start and end of a signal array. "
        "Move Pip east by the index where a pair adds up to the target."
    )
    p11["instructions"] = (
        "First line: sorted comma-separated integers. Second line: target sum. "
        "Use left and right pointers to find the pair summing to target, then move EAST by the left index."
    )
    p11["explanation"] = (
        "Two pointers start at opposite ends of a sorted array. If the sum is too small, advance left; "
        "if too large, move right inward. This runs in O(n) time and O(1) space."
    )
    p11["analogy"] = "Two scouts walking inward from opposite ends of a trail until they meet at the target."
    p11["example"] = (
        "l, r = 0, len(nums) - 1\nwhile l < r:\n    s = nums[l] + nums[r]\n    if s < target: l += 1\n    elif s > target: r -= 1\n    else: break"
    )
    p11["starter"] = (
        'nums = [int(x) for x in input().split(",")]\n'
        "target = int(input())\n"
        "# Use two pointers (l, r) and move_forward() l times.\n"
    )
    p11["solution"] = (
        'nums = [int(x) for x in input().split(",")]\n'
        "target = int(input())\n"
        "l = 0\n"
        "r = len(nums) - 1\n"
        "while l < r:\n"
        "    s = nums[l] + nums[r]\n"
        "    if s == target:\n"
        "        break\n"
        "    if s < target:\n"
        "        l += 1\n"
        "    else:\n"
        "        r -= 1\n"
        "for _ in range(l):\n"
        "    robot.move_forward()\n"
    )
    p11["scene"] = {**trail(["#######", "#S.G..#", "#######"]), "input": "1,2,5,7,12\n12"}
    p11["hidden"] = [
        {**trail(["######", "#SG..#", "######"]), "input": "1,4,6,8\n10"}
    ]
    p11["mistake"] = "When nums[l] + nums[r] is smaller than target, move l right (l += 1)."

    # =========================================================================
    # JAVASCRIPT: Intermediate -> Advanced -> DSA (8 missions)
    # =========================================================================
    add(
        "javascript",
        "Lantern map",
        "Hash map frequency counting",
        "Repeated switch pulses flip lanterns back off. Only lanterns pulsed an odd number of times end up lit.",
        "Parse the array of IDs. Count occurrences with an object or Map and emit TOGGLE for each ID with an odd count.",
        "Using a Map or object lets you count event frequencies in O(n) time.",
        "Flipping a switch an even number of times cancels itself out.",
        "const counts = new Map();\nfor (const id of ids) counts.set(id, (counts.get(id) || 0) + 1);",
        "const ids = JSON.parse(input);\n// Count occurrences and toggle IDs with an odd count.",
        'const ids = JSON.parse(input);\nconst counts = new Map();\nfor (const id of ids) counts.set(id, (counts.get(id) || 0) + 1);\nfor (const [id, n] of counts) {\n  if (n % 2 === 1) console.log("TOGGLE " + id);\n}',
        bank("garden", [1, 0, 1, 0], input="[0,1,2,1,0,0,2,2]"),
        [bank("garden", [0, 1, 0, 1], input="[3,3,1,3]")],
        mistake="Check n % 2 === 1 to toggle only odd-count IDs.",
        tier="Intermediate",
    )
    add(
        "javascript",
        "Chained relays",
        "map / filter / reduce",
        "Sensor frames include a voltage reading. Keep only frames with voltage >= 5, convert to ID, and toggle them.",
        "Parse the array of {id, v} objects. Use filter and map to select IDs where v >= 5 and toggle each.",
        "Chaining array methods keeps data transformations readable and side-effect free.",
        "An assembly line filters defective parts, extracts labels, and ships the rest.",
        "const ids = frames.filter(f => f.v >= 5).map(f => f.id);",
        "const frames = JSON.parse(input);\n// Filter v >= 5, map to id, and toggle each.",
        'const frames = JSON.parse(input);\nframes.filter(f => f.v >= 5).map(f => f.id).forEach(id => console.log("TOGGLE " + id));',
        bank(
            "garden",
            [1, 0, 1, 1],
            input='[{"id":0,"v":7},{"id":1,"v":2},{"id":2,"v":5},{"id":3,"v":9}]',
        ),
        [
            bank(
                "garden",
                [0, 1, 0, 0],
                input='[{"id":1,"v":6},{"id":2,"v":4}]',
            )
        ],
        mistake="Use >= 5 so frames right at the threshold are included.",
        tier="Intermediate",
    )
    add(
        "javascript",
        "Pulse queue",
        "Queue (FIFO)",
        "A priority controller buffers events. Process each lantern ID strictly in FIFO queue order.",
        "Parse {events}. Push all events with priority === 'hi' first, then 'lo' into a queue, and toggle the unique first 2 items dequeued.",
        "A FIFO queue serves items in the exact order they were enqueued.",
        "A ticket line serves the person who arrived first.",
        "const q = [];\nq.push(item);\nconst next = q.shift();",
        "const events = JSON.parse(input);\n// Enqueue hi-priority events, then lo-priority, and dequeue the first 2.",
        'const events = JSON.parse(input);\nconst q = [];\nfor (const e of events) if (e.p === "hi") q.push(e.id);\nfor (const e of events) if (e.p === "lo") q.push(e.id);\nfor (let i = 0; i < 2 && q.length; i++) console.log("TOGGLE " + q.shift());',
        bank(
            "garden",
            [0, 1, 0, 1],
            input='[{"id":0,"p":"lo"},{"id":3,"p":"hi"},{"id":1,"p":"hi"}]',
        ),
        [
            bank(
                "garden",
                [1, 0, 1, 0],
                input='[{"id":2,"p":"hi"},{"id":0,"p":"lo"},{"id":3,"p":"lo"}]',
            )
        ],
        mistake="Dequeue with shift() from the front of the queue, not pop() from the back.",
        tier="Advanced",
    )
    add(
        "javascript",
        "Nested garden",
        "Recursion & flattening",
        "Garden sectors are grouped in nested arrays. Flatten the structure recursively and toggle each lantern.",
        "Parse the nested array of lantern IDs. Write a recursive flatten(arr) function and toggle every ID.",
        "Recursion cleanly traverses tree-like nested structures of arbitrary depth.",
        "Open every folder and subfolder until you only see files.",
        "function flat(a) {\n  return Array.isArray(a) ? a.flatMap(flat) : [a];\n}",
        "const tree = JSON.parse(input);\n// Recursively flatten tree and toggle each ID.",
        'const tree = JSON.parse(input);\nfunction flat(a) {\n  return Array.isArray(a) ? a.flatMap(flat) : [a];\n}\nfor (const id of flat(tree)) console.log("TOGGLE " + id);',
        bank("garden", [1, 0, 1, 1], input="[0,[2,[3]]]"),
        [bank("garden", [0, 1, 1, 0], input="[[1],[[2]]]")],
        mistake="Check Array.isArray(x) before recursing.",
        tier="Advanced",
    )
    add(
        "javascript",
        "Mirror lanterns",
        "Two pointers",
        "A sorted array of energies holds two indices summing to a target. Find the pair with two pointers and toggle both indices (mod 4).",
        "Parse {nums, target}. Use left/right pointers to find l < r with nums[l] + nums[r] === target. Toggle l and r.",
        "On sorted arrays, moving left up increases the sum and moving right down decreases it.",
        "Pinch inward from both ends of a ruler toward the matching balance point.",
        "let l = 0, r = nums.length - 1;\nwhile (l < r) { ... }",
        "const {nums, target} = JSON.parse(input);\n// Use two pointers to find l and r, then toggle both.",
        'const {nums, target} = JSON.parse(input);\nlet l = 0, r = nums.length - 1;\nwhile (l < r) {\n  const s = nums[l] + nums[r];\n  if (s === target) {\n    console.log("TOGGLE " + l);\n    console.log("TOGGLE " + r);\n    break;\n  }\n  if (s < target) l++; else r--;\n}',
        bank("garden", [1, 0, 1, 0], input='{"nums":[2,5,8,12],"target":10}'),
        [bank("garden", [0, 1, 0, 1], input='{"nums":[1,3,6,9],"target":12}')],
        mistake="Break after finding and toggling the matching pair.",
        tier="DSA",
    )
    add(
        "javascript",
        "Balanced gates",
        "Stack bracket matching",
        "Only valid bracketed gate strings open the lantern relay.",
        "Parse the array of bracket strings. Use a stack to check each string; toggle the index of every balanced string.",
        "Push opening brackets onto a stack and pop when seeing a matching closing bracket. Valid strings leave the stack empty.",
        "Every opened door must close in reverse order before you exit.",
        'const pairs = {")":"(","]":"["};',
        "const items = JSON.parse(input);\n// Toggle the index of each balanced bracket string.",
        'const items = JSON.parse(input);\nconst pairs = {")":"(","]":"["};\nfunction ok(s) {\n  const st = [];\n  for (const ch of s) {\n    if (ch === "(" || ch === "[") st.push(ch);\n    else if (st.pop() !== pairs[ch]) return false;\n  }\n  return st.length === 0;\n}\nfor (let i = 0; i < items.length; i++) if (ok(items[i])) console.log("TOGGLE " + i);',
        bank("garden", [1, 0, 1, 0], input='["([])","([)]","()[]","(("]'),
        [bank("garden", [0, 1, 0, 1], input='["(]","[]","((]","(())"]')],
        mistake="Return st.length === 0 at the end so unclosed brackets fail.",
        tier="DSA",
    )
    add(
        "javascript",
        "Binary beacon",
        "Binary search",
        "Locate the target signal inside a sorted array and toggle the lantern at its index.",
        "Parse {nums, target}. Implement binary search to find the index of target and toggle that lantern.",
        "Halving the search range each iteration finds an item in O(log n) steps.",
        "Open a dictionary in the middle and discard the half that cannot contain the word.",
        "const mid = Math.floor((lo + hi) / 2);",
        "const {nums, target} = JSON.parse(input);\n// Binary search for target and toggle its index.",
        'const {nums, target} = JSON.parse(input);\nlet lo = 0, hi = nums.length - 1;\nwhile (lo <= hi) {\n  const mid = Math.floor((lo + hi) / 2);\n  if (nums[mid] === target) { console.log("TOGGLE " + mid); break; }\n  if (nums[mid] < target) lo = mid + 1; else hi = mid - 1;\n}',
        bank("garden", [0, 0, 1, 0], input='{"nums":[4,9,15,22],"target":15}'),
        [bank("garden", [0, 1, 0, 0], input='{"nums":[1,7,14,20],"target":7}')],
        mistake="Use Math.floor((lo + hi) / 2) in JavaScript because / produces floats.",
        tier="DSA",
    )
    add(
        "javascript",
        "Peak pulse",
        "Sliding window",
        "Light up the two adjacent lanterns whose pulse sum is highest.",
        "Parse an array of 4 numbers. Find the window [i, i+1] with the largest sum and toggle both i and i+1.",
        "Track the best window sum and its start index while sliding across the array in O(n).",
        "Move a two-slot frame across the board and remember its brightest position.",
        "let best = 0, bestSum = a[0] + a[1];",
        "const a = JSON.parse(input);\n// Find the max-sum pair [i, i+1] and toggle both.",
        'const a = JSON.parse(input);\nlet best = 0, bestSum = a[0] + a[1];\nfor (let i = 1; i < a.length - 1; i++) {\n  const s = a[i] + a[i + 1];\n  if (s > bestSum) { bestSum = s; best = i; }\n}\nconsole.log("TOGGLE " + best);\nconsole.log("TOGGLE " + (best + 1));',
        bank("garden", [0, 1, 1, 0], input="[1,5,6,2]"),
        [bank("garden", [0, 0, 1, 1], input="[2,1,4,8]")],
        mistake="Stop the loop at i < a.length - 1 so a[i + 1] stays in bounds.",
        tier="DSA",
    )

    # =========================================================================
    # SQL: Intermediate -> Advanced -> DSA (6 missions)
    # =========================================================================
    for (
        title,
        concept,
        story,
        goal,
        explain,
        analogy,
        example,
        starter,
        query,
        mistake,
        tier,
    ) in [
        (
            "Busy sectors",
            "HAVING group filter",
            "Flag sectors that moved more than 5 parcels in total.",
            "Return sector and SUM(parcels) for sectors whose total parcels exceed 5, sorted by sector.",
            "WHERE filters rows before grouping. HAVING filters groups after GROUP BY and aggregation.",
            "Weigh each full crate after packing, not individual boxes beforehand.",
            "SELECT sector, COUNT(*) FROM shipments GROUP BY sector HAVING COUNT(*) >= 1;",
            "SELECT sector, SUM(parcels) FROM shipments\nGROUP BY sector\n-- Filter grouped totals",
            "SELECT sector, SUM(parcels) FROM shipments GROUP BY sector HAVING SUM(parcels) > 5 ORDER BY sector;",
            "Use HAVING for aggregate conditions; WHERE cannot filter SUM().",
            "Intermediate",
        ),
        (
            "Above average",
            "Scalar subqueries",
            "Find every shipment larger than the average parcel count.",
            "Return id, courier, and parcels for rows where parcels > AVG(parcels), ordered by id.",
            "A scalar subquery computes a single summary value that the outer WHERE clause can compare against.",
            "Calculate the class average first, then list every student who scored higher.",
            "SELECT id FROM shipments WHERE parcels > (SELECT AVG(parcels) FROM shipments);",
            "SELECT id, courier, parcels FROM shipments\n-- Compare with the average",
            "SELECT id, courier, parcels FROM shipments WHERE parcels > (SELECT AVG(parcels) FROM shipments) ORDER BY id;",
            "Wrap the inner SELECT AVG(...) query in parentheses.",
            "Intermediate",
        ),
        (
            "Courier archive",
            "Common Table Expressions (CTE)",
            "Organize the sector summary into a named temporary result before selecting the top sector.",
            "Using a WITH totals AS (...) CTE, return sector and total for the sector with the highest parcel total.",
            "A CTE gives a subquery a clear name at the top of the query, making multi-step SQL readable.",
            "Write down a subtotal on a scratchpad before picking the winner.",
            "WITH totals AS (SELECT sector, SUM(parcels) AS total FROM shipments GROUP BY sector) SELECT * FROM totals;",
            "WITH totals AS (\n  SELECT sector, SUM(parcels) AS total FROM shipments GROUP BY sector\n)\n-- Select the largest sector",
            "WITH totals AS (SELECT sector, SUM(parcels) AS total FROM shipments GROUP BY sector) SELECT sector, total FROM totals ORDER BY total DESC, sector LIMIT 1;",
            "Break ties deterministically with sector ascending before LIMIT 1.",
            "Advanced",
        ),
        (
            "Running manifest",
            "Window running sum",
            "Track the cumulative parcel total as each manifest arrives in id order.",
            "Return id, parcels, and the running SUM(parcels) OVER (ORDER BY id), ordered by id.",
            "Window functions compute aggregates across related rows without collapsing them into one group row.",
            "Keep a running odometer reading after every trip.",
            "SELECT id, SUM(parcels) OVER (ORDER BY id) FROM shipments ORDER BY id;",
            "SELECT id, parcels,\n  -- Add running SUM window\nFROM shipments ORDER BY id;",
            "SELECT id, parcels, SUM(parcels) OVER (ORDER BY id) FROM shipments ORDER BY id;",
            "Include ORDER BY id inside OVER (...) to make the sum cumulative.",
            "Advanced",
        ),
        (
            "Top ranks",
            "Window DENSE_RANK()",
            "Rank every shipment from heaviest to lightest without leaving gaps on ties.",
            "Return courier, parcels, and DENSE_RANK() OVER (ORDER BY parcels DESC) ordered by parcels DESC, id.",
            "DENSE_RANK assigns equal ranks to ties and increments by 1 for the next distinct value.",
            "Two runners tied for 1st place are followed by 2nd place, not 3rd.",
            "SELECT id, DENSE_RANK() OVER (ORDER BY parcels DESC) FROM shipments;",
            "SELECT courier, parcels,\n  -- Rank shipments densely\nFROM shipments ORDER BY parcels DESC, id;",
            "SELECT courier, parcels, DENSE_RANK() OVER (ORDER BY parcels DESC) FROM shipments ORDER BY parcels DESC, id;",
            "Use DENSE_RANK(), not RANK() or ROW_NUMBER(), to avoid gaps on ties.",
            "DSA",
        ),
        (
            "Sector champions",
            "Partitioned ROW_NUMBER()",
            "Identify the single heaviest shipment inside each sector.",
            "Using a CTE with ROW_NUMBER() OVER (PARTITION BY sector ORDER BY parcels DESC, id), return sector, courier, parcels for rn = 1 ordered by sector.",
            "PARTITION BY resets the window ranking independently for each group, solving classic top-K-per-group problems.",
            "Crown one champion inside each division separately.",
            "WITH ranked AS (SELECT *, ROW_NUMBER() OVER (PARTITION BY sector ORDER BY parcels DESC, id) AS rn FROM shipments) SELECT sector, courier FROM ranked WHERE rn = 1;",
            "WITH ranked AS (\n  SELECT sector, courier, parcels,\n    -- Partition by sector and rank\n  FROM shipments\n)\nSELECT sector, courier, parcels FROM ranked WHERE rn = 1 ORDER BY sector;",
            "WITH ranked AS (SELECT sector, courier, parcels, ROW_NUMBER() OVER (PARTITION BY sector ORDER BY parcels DESC, id) AS rn FROM shipments) SELECT sector, courier, parcels FROM ranked WHERE rn = 1 ORDER BY sector;",
            "Always filter rn = 1 in the outer query because window functions run after WHERE.",
            "DSA",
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
            case(query, records),
            [case(query, other)],
            mistake,
            tier=tier,
        )

    # =========================================================================
    # C: Intermediate -> Advanced -> DSA (4 missions, teaching-runtime safe)
    # =========================================================================
    add(
        "c",
        "Pointer swap",
        "Pointer indirection",
        "Two diagnostic registers arrived reversed. Swap them through pointers before writing to cells 0 and 1.",
        "Read a and b. Use int *pa = &a, int *pb = &b, and a temp int to swap their values, then WRITE 0 a and WRITE 1 b.",
        "A temporary variable preserves one value while pointers overwrite the original registers in place.",
        "Swap two cups of liquid by pouring one into a spare glass first.",
        "int t = *pa;\n*pa = *pb;\n*pb = t;",
        'int a;\nint b;\nscanf("%d", &a);\nscanf("%d", &b);\nint *pa = &a;\nint *pb = &b;\n// Swap using pa and pb, then write a to 0 and b to 1.',
        'int a;\nint b;\nscanf("%d", &a);\nscanf("%d", &b);\nint *pa = &a;\nint *pb = &b;\nint t = *pa;\n*pa = *pb;\n*pb = t;\nprintf("WRITE 0 %d\\nWRITE 1 %d\\n", a, b);',
        bank("memory", [9, 4, 0, 0], input="4 9"),
        [bank("memory", [2, 7, 0, 0], input="7 2")],
        mistake="Save *pa in a temporary int before assigning *pa = *pb.",
        tier="Intermediate",
    )
    add(
        "c",
        "Checksum accumulator",
        "Loop accumulation",
        "Compute the triangular checksum 1 + 2 + ... + n to validate the memory block.",
        "Read n. Accumulate the sum from 1 through n in a loop and WRITE 0 sum.",
        "An accumulator starts at 0 and adds each term of the series on every iteration.",
        "Drop 1 coin on day one, 2 on day two, and keep track of the jar total.",
        "int sum = 0;\nfor (int i = 1; i <= n; i++) {\n    sum = sum + i;\n}",
        'int n;\nscanf("%d", &n);\nint sum = 0;\n// Accumulate 1..n and write to cell 0.',
        'int n;\nscanf("%d", &n);\nint sum = 0;\nfor (int i = 1; i <= n; i++) {\n    sum = sum + i;\n}\nprintf("WRITE 0 %d\\n", sum);',
        bank("memory", [15, 0, 0, 0], input="5"),
        [bank("memory", [28, 0, 0, 0], input="7")],
        mistake="Use i <= n so n itself is included in the sum.",
        tier="Intermediate",
    )
    add(
        "c",
        "Bit parity",
        "Binary bit counting",
        "The memory bus checks how many 1-bits are set in a control byte.",
        "Read a positive integer n. Repeatedly inspect n % 2 and halve n with n = n / 2 to count 1-bits. WRITE 1 count.",
        "Repeated division by 2 peels off the least significant binary bit on every iteration in O(log n) steps.",
        "Read a binary number from right to left one digit at a time.",
        "while (n > 0) {\n    bits = bits + (n % 2);\n    n = n / 2;\n}",
        'int n;\nscanf("%d", &n);\nint bits = 0;\n// Count 1-bits and write to cell 1.',
        'int n;\nscanf("%d", &n);\nint bits = 0;\nwhile (n > 0) {\n    bits = bits + (n % 2);\n    n = n / 2;\n}\nprintf("WRITE 1 %d\\n", bits);',
        bank("memory", [0, 3, 0, 0], input="13"),
        [bank("memory", [0, 2, 0, 0], input="10")],
        mistake="13 in binary is 1101, which has 3 set bits.",
        tier="Advanced",
    )
    add(
        "c",
        "Fibonacci bus",
        "Iterative DP state",
        "Populate the bus with consecutive Fibonacci numbers using O(1) memory.",
        "Read n (n >= 1). Compute F(n) iteratively with prev=0, curr=1. WRITE 0 F(n) and WRITE 1 F(n-1).",
        "Iterative DP keeps only the last two states instead of exponential recursion or a large array.",
        "Slide two bookmarks forward along a sequence, computing the next value from their sum.",
        "int next = prev + curr;\nprev = curr;\ncurr = next;",
        'int n;\nscanf("%d", &n);\nint prev = 0;\nint curr = 1;\n// Advance to F(n) and write F(n) to 0, F(n-1) to 1.',
        'int n;\nscanf("%d", &n);\nint prev = 0;\nint curr = 1;\nfor (int i = 2; i <= n; i++) {\n    int next = prev + curr;\n    prev = curr;\n    curr = next;\n}\nprintf("WRITE 0 %d\\nWRITE 1 %d\\n", curr, prev);',
        bank("memory", [8, 5, 0, 0], input="6"),
        [bank("memory", [13, 8, 0, 0], input="7")],
        mistake="Start the loop at i = 2 because prev=F(0) and curr=F(1) are already set.",
        tier="DSA",
    )

    # =========================================================================
    # C++: Intermediate -> Advanced -> DSA (4 missions, teaching-runtime safe)
    # =========================================================================
    add(
        "cpp",
        "Layered rampart",
        "Bounded loop allocation",
        "Build as many huts as timber allows across the three hillside plots, never exceeding 3 plots.",
        "Read wood. Build a HUT (cost 1) on plots 0, 1, 2 while wood >= 1 and plot < 3.",
        "Combining two conditions with && keeps both your resource budget and plot index safe.",
        "Stop placing bricks when you run out of mortar or reach the end of the wall.",
        "while (plot < 3 && wood >= 1) { ... }",
        "int wood;\nstd::cin >> wood;\n// Build huts across plots 0..2 without exceeding wood.",
        'int wood;\nstd::cin >> wood;\nint plot = 0;\nwhile (plot < 3 && wood >= 1) {\n    std::cout << "BUILD " << plot << " HUT\\n";\n    wood = wood - 1;\n    plot = plot + 1;\n}',
        bank("kingdom", ["HUT", "HUT", "—"], wood=2, input="2"),
        [bank("kingdom", ["HUT", "HUT", "HUT"], wood=3, input="5")],
        mistake="Guard both plot < 3 and wood >= 1.",
        tier="Intermediate",
    )
    add(
        "cpp",
        "Euclid's surveyor",
        "GCD (Euclidean algorithm)",
        "Find the greatest common divisor of two lot measurements and place a TOWER on plot gcd % 3.",
        "Read a and b. Use Euclid's algorithm while (b != 0) to compute gcd(a, b). Build TOWER on plot gcd % 3.",
        "Euclid's algorithm shrinks (a, b) to (b, a % b) until b reaches 0, running in O(log min(a, b)).",
        "Tile a rectangle with the largest square tile that fits evenly along both sides.",
        "while (b != 0) {\n    int t = a % b;\n    a = b;\n    b = t;\n}",
        "int a;\nint b;\nstd::cin >> a;\nstd::cin >> b;\n// Compute gcd(a, b) and build TOWER on plot gcd % 3.",
        'int a;\nint b;\nstd::cin >> a;\nstd::cin >> b;\nwhile (b != 0) {\n    int t = a % b;\n    a = b;\n    b = t;\n}\nstd::cout << "BUILD " << (a % 3) << " TOWER\\n";',
        bank("kingdom", ["—", "TOWER", "—"], wood=2, input="12 8"),
        [bank("kingdom", ["TOWER", "—", "—"], wood=2, input="18 12")],
        mistake="When the loop finishes, the GCD is stored in a.",
        tier="Intermediate",
    )
    add(
        "cpp",
        "Square plots",
        "Integer square root search",
        "Find the largest integer side k whose square fits inside area n, and build a HUT on plot k % 3.",
        "Read n. Increment k while (k + 1) * (k + 1) <= n. Build HUT on plot k % 3.",
        "Testing k * k <= n avoids floating-point rounding errors and finds the exact floor square root.",
        "Expand a square courtyard one row at a time until the next ring exceeds your land.",
        "int k = 0;\nwhile ((k + 1) * (k + 1) <= n) {\n    k = k + 1;\n}",
        "int n;\nstd::cin >> n;\n// Find floor(sqrt(n)) and build HUT on plot k % 3.",
        'int n;\nstd::cin >> n;\nint k = 0;\nwhile ((k + 1) * (k + 1) <= n) {\n    k = k + 1;\n}\nstd::cout << "BUILD " << (k % 3) << " HUT\\n";',
        bank("kingdom", ["—", "HUT", "—"], wood=1, input="20"),
        [bank("kingdom", ["—", "—", "HUT"], wood=1, input="26")],
        mistake="Check (k + 1) * (k + 1) <= n before incrementing k.",
        tier="Advanced",
    )
    add(
        "cpp",
        "Greedy mason",
        "Greedy change-making",
        "Maximize building value with a fixed timber budget across plots 0, 1, and 2.",
        "Read wood. For each plot 0..2, greedily build MILL (3 wood) if wood >= 3, else TOWER (2 wood) if wood >= 2, else HUT (1 wood) if wood >= 1.",
        "Choosing the largest affordable option at each step is the core greedy strategy for canonical denominations (3, 2, 1).",
        "Make change using the biggest bills first so you finish with the fewest coins.",
        "if (wood >= 3) { ... } else if (wood >= 2) { ... } else if (wood >= 1) { ... }",
        "int wood;\nstd::cin >> wood;\n// Greedily fill plots 0..2 using MILL(3), TOWER(2), HUT(1).",
        'int wood;\nstd::cin >> wood;\nfor (int i = 0; i < 3; i++) {\n    if (wood >= 3) {\n        std::cout << "BUILD " << i << " MILL\\n";\n        wood = wood - 3;\n    } else if (wood >= 2) {\n        std::cout << "BUILD " << i << " TOWER\\n";\n        wood = wood - 2;\n    } else if (wood >= 1) {\n        std::cout << "BUILD " << i << " HUT\\n";\n        wood = wood - 1;\n    }\n}',
        bank("kingdom", ["MILL", "TOWER", "—"], wood=5, input="5"),
        [bank("kingdom", ["MILL", "HUT", "—"], wood=4, input="4")],
        mistake="Subtract the building cost from wood immediately after each BUILD order.",
        tier="DSA",
    )

    # =========================================================================
    # JAVA: Intermediate -> Advanced -> DSA (4 missions, teaching-runtime safe)
    # =========================================================================
    add(
        "java",
        "Rush hour waves",
        "Multi-branch classification",
        "Dispatch all three signals based on the incoming passenger wave.",
        "Read passengers from args[0]. If >= 10 set all 3 GREEN; else if >= 5 set 0 GREEN, 1 AMBER, 2 RED; else set all 3 AMBER.",
        "Testing thresholds from highest to lowest prevents overlapping ranges.",
        "A traffic control room switches between light, moderate, and heavy congestion presets.",
        "if (p >= 10) { ... } else if (p >= 5) { ... } else { ... }",
        "int p = Integer.parseInt(args[0]);\n// Classify passenger wave and emit signals 0, 1, 2.",
        'int p = Integer.parseInt(args[0]);\nif (p >= 10) {\n    for (int i = 0; i < 3; i++) System.out.println("SIGNAL " + i + " GREEN");\n} else if (p >= 5) {\n    System.out.println("SIGNAL 0 GREEN");\n    System.out.println("SIGNAL 1 AMBER");\n    System.out.println("SIGNAL 2 RED");\n} else {\n    for (int i = 0; i < 3; i++) System.out.println("SIGNAL " + i + " AMBER");\n}',
        bank("city", ["GREEN", "AMBER", "RED"], input="7"),
        [bank("city", ["GREEN", "GREEN", "GREEN"], input="12")],
        mistake="Test p >= 10 before p >= 5.",
        tier="Intermediate",
    )
    add(
        "java",
        "Prime junction",
        "Primality testing",
        "Only prime route numbers receive priority GREEN clearance at junction 0.",
        "Read n from args[0]. Test divisors d from 2 while d * d <= n. Set SIGNAL 0 GREEN if prime, else AMBER.",
        "If n has a factor larger than sqrt(n), it also has a smaller paired factor <= sqrt(n).",
        "Check only up to the halfway point of factor pairs instead of every number up to n.",
        "for (int d = 2; d * d <= n; d++) {\n    if (n % d == 0) prime = 0;\n}",
        "int n = Integer.parseInt(args[0]);\nint prime = 1;\nif (n < 2) prime = 0;\n// Check divisors d*d <= n and emit SIGNAL 0.",
        'int n = Integer.parseInt(args[0]);\nint prime = 1;\nif (n < 2) prime = 0;\nfor (int d = 2; d * d <= n; d++) {\n    if (n % d == 0) prime = 0;\n}\nif (prime == 1) {\n    System.out.println("SIGNAL 0 GREEN");\n} else {\n    System.out.println("SIGNAL 0 AMBER");\n}',
        bank("city", ["GREEN", "RED", "RED"], input="13"),
        [bank("city", ["AMBER", "RED", "RED"], input="15")],
        mistake="Numbers below 2 are not prime.",
        tier="Intermediate",
    )
    add(
        "java",
        "Collatz routing",
        "State-transition simulation",
        "Count how many Collatz steps reduce n to 1, then route signal steps % 3 to GREEN.",
        "Read n from args[0]. While n > 1: if even divide by 2, else n = 3 * n + 1. Count steps and set SIGNAL (steps % 3) GREEN.",
        "Simulation loops update state according to a transition rule until a terminal condition is reached.",
        "Follow a bouncing tram rule until it arrives at the depot.",
        "while (n > 1) {\n    if (n % 2 == 0) n = n / 2; else n = 3 * n + 1;\n    steps = steps + 1;\n}",
        "int n = Integer.parseInt(args[0]);\nint steps = 0;\n// Simulate Collatz steps until n == 1.",
        'int n = Integer.parseInt(args[0]);\nint steps = 0;\nwhile (n > 1) {\n    if (n % 2 == 0) {\n        n = n / 2;\n    } else {\n        n = 3 * n + 1;\n    }\n    steps = steps + 1;\n}\nSystem.out.println("SIGNAL " + (steps % 3) + " GREEN");',
        bank("city", ["RED", "RED", "GREEN"], input="6"),
        [bank("city", ["GREEN", "RED", "RED"], input="8")],
        mistake="Increment steps once per loop iteration.",
        tier="Advanced",
    )
    add(
        "java",
        "Binary signal search",
        "Binary search halving",
        "Find how many binary search midpoints are checked to locate target inside [0, 7] and set signal (checks % 3) GREEN.",
        "Read target from args[0]. Run binary search on lo=0, hi=7 counting each mid check until mid == target. Emit SIGNAL (checks % 3) GREEN.",
        "Each binary search probe eliminates half the remaining candidates.",
        "Count how many guesses it takes to find a tram stop using the midpoint strategy.",
        "int mid = (lo + hi) / 2;\nchecks = checks + 1;",
        "int target = Integer.parseInt(args[0]);\nint lo = 0;\nint hi = 7;\nint checks = 0;\nint found = 0;\n// Count binary search checks and emit SIGNAL (checks % 3) GREEN.",
        'int target = Integer.parseInt(args[0]);\nint lo = 0;\nint hi = 7;\nint checks = 0;\nint found = 0;\nwhile (lo <= hi && found == 0) {\n    int mid = (lo + hi) / 2;\n    checks = checks + 1;\n    if (mid == target) {\n        found = 1;\n    } else if (mid < target) {\n        lo = mid + 1;\n    } else {\n        hi = mid - 1;\n    }\n}\nSystem.out.println("SIGNAL " + (checks % 3) + " GREEN");',
        bank("city", ["RED", "GREEN", "RED"], input="3"),
        [bank("city", ["GREEN", "RED", "RED"], input="6")],
        mistake="Count checks right after computing mid so the winning check is included.",
        tier="DSA",
    )
