"""Pure game transitions. All coordinates are (column, row)."""

from copy import deepcopy


class GameError(ValueError):
    pass


MOVES = {"NORTH": (0, -1), "SOUTH": (0, 1), "EAST": (1, 0), "WEST": (-1, 0)}
INITIAL = {"memory": 0, "kingdom": "—", "city": "RED", "garden": 0}


def position(tiles, marker):
    return next(
        (
            [x, y]
            for y, row in enumerate(tiles)
            for x, t in enumerate(row)
            if t == marker
        ),
        None,
    )


def initial(scene):
    kind = scene["kind"]
    if kind == "trail":
        return {"pos": position(scene["tiles"], "S"), "inventory": [], "collected": []}
    if kind == "archive":
        return {"rows": []}
    return {
        "cells": [INITIAL[kind]] * len(scene["target"]),
        **({"wood": scene["wood"]} if kind == "kingdom" else {}),
    }


def transition(scene, state, line):
    parts = line.split()
    if not parts:
        return
    op = parts[0]
    kind = scene["kind"]
    if kind == "trail":
        x, y = state["pos"]
        if op == "COLLECT" and len(parts) == 1:
            if scene["tiles"][y][x] != "*" or [x, y] in state["collected"]:
                raise GameError("There is no crystal to collect on this tile.")
            state["collected"].append([x, y])
            state["inventory"].append("crystal")
        elif op in MOVES and len(parts) == 1:
            dx, dy = MOVES[op]
            x, y = x + dx, y + dy
            if (
                not (0 <= y < len(scene["tiles"]) and 0 <= x < len(scene["tiles"][y]))
                or scene["tiles"][y][x] == "#"
            ):
                raise GameError(
                    "Pip reached a wall. Check the next direction on the map."
                )
            state["pos"] = [x, y]
        else:
            raise GameError(
                "Use NORTH, SOUTH, EAST, WEST or COLLECT, one command per line."
            )
        return
    command, count = {
        "memory": ("WRITE", 3),
        "kingdom": ("BUILD", 3),
        "city": ("SIGNAL", 3),
        "garden": ("TOGGLE", 2),
    }[kind]
    if op != command or len(parts) != count:
        raise GameError(f"Expected {command} followed by {count - 1} argument(s).")
    if not parts[1].isascii() or not parts[1].isdigit() or len(parts[1]) > 4:
        raise GameError("Use a whole-number index starting at zero.")
    index = int(parts[1])
    if index >= len(state["cells"]):
        raise GameError(f"Index {index} is outside the map.")
    if kind == "memory":
        try:
            value = int(parts[2])
        except ValueError:
            raise GameError("WRITE needs an integer value.")
        if not -32768 <= value <= 32767:
            raise GameError("Cell values must fit in a signed 16-bit integer.")
    elif kind == "kingdom":
        value = parts[2]
        cost = {"HUT": 1, "TOWER": 2, "MILL": 3}.get(value)
        if not cost or state["cells"][index] != "—":
            raise GameError("Choose an empty plot and a HUT, TOWER or MILL.")
        if state["wood"] < cost:
            raise GameError("There is not enough timber for that building.")
        state["wood"] -= cost
    elif kind == "city":
        value = parts[2]
        if value not in ("RED", "AMBER", "GREEN"):
            raise GameError("Signals accept RED, AMBER or GREEN.")
    else:
        value = 1 - state["cells"][index]
    state["cells"][index] = value


def replay(scene, lines):
    state = initial(scene)
    frames = [{"action": "Checkpoint", "state": deepcopy(state)}]
    for line in lines:
        if not line.strip():
            continue
        if len(frames) > 128:
            return frames, False, "The mission accepts at most 128 actions."
        try:
            transition(scene, state, line.strip())
        except GameError as e:
            return frames, False, str(e)
        frames.append({"action": line.strip(), "state": deepcopy(state)})
    if scene["kind"] == "trail":
        won = state["pos"] == position(scene["tiles"], "G") and len(
            state["inventory"]
        ) == sum(row.count("*") for row in scene["tiles"])
    else:
        won = state["cells"] == scene["target"]
    return (
        frames,
        won,
        "Objective complete."
        if won
        else "Compare the final state with the objective and try another run.",
    )
