"""The docking game: a capsule, a space station, and Newton's laws.

Everything is in meters, seconds and radians. The docking port is at (0, 0) and faces down,
so the capsule has to come up from below with its nose pointing straight up.
There's no air and no friction in space: once you're moving, you keep moving until a thruster stops you.
"""
import math
import random

DT = 0.2                 # seconds per step (5 steps a second)
MAX_TIME = 120.0         # seconds before the attempt runs out of time (some levels allow longer)
FORWARD_ACCEL = 0.25     # m/s² from the main thrusters (pushing the nose forward)
REVERSE_FACTOR = 0.6     # the braking thrusters (pushing backward) are a bit weaker
SIDE_ACCEL = 0.12        # m/s² from the small side thrusters
TURN_ACCEL = 0.5         # rad/s² from the turning thrusters
FUEL_PER_SECOND = 0.8    # fuel (%) the main thrusters burn each second at full power
NOSE = 2.0               # meters from the capsule's middle to its nose (the docking hatch)
LOST_DISTANCE = 250.0    # flew this far away: lost in space

# What counts as a good docking. Levels 1-4 are a bit easier than real life; level 5 uses real-life limits
# (real capsules touch the port at about 0.1 m/s, slower than a slow walk).
GAME_LIMITS = {"speed": 0.4,      # m/s, coming in
               "offset": 0.5,     # m, how far the nose may be from the center of the port
               "side_speed": 0.25,  # m/s, sliding sideways
               "angle": 8.0,      # degrees, how far the nose may be from pointing straight up
               "spin": 0.1}       # radians per second
REAL_LIMITS = {"speed": 0.1, "offset": 0.2, "side_speed": 0.1, "angle": 4.0, "spin": 0.05}

# The station, as rectangles (x1, y1, x2, y2). The docking module hangs down to the port at (0, 0).
STATION = [(-3.0, 0.0, 3.0, 12.0),      # docking module
           (-45.0, 9.0, 45.0, 12.0)]    # main truss
PANELS = [(-45.0, 4.0, -25.0, 17.0), (25.0, 4.0, 45.0, 17.0)]   # solar panels (just for looks)

# Practice levels: the AI starts close and easy, and moves up a level each time it masters one
LEVELS = [
    {"name": "Final approach", "dist": (5, 10), "side": 0.3, "angle": 4, "drift": 0.0, "spin": 0.0},
    {"name": "Straight in", "dist": (15, 25), "side": 2, "angle": 10, "drift": 0.0, "spin": 0.0},
    {"name": "A bit off to the side", "dist": (25, 45), "side": 10, "angle": 30, "drift": 0.2, "spin": 0.02},
    {"name": "Drifting and tilted", "dist": (40, 70), "side": 25, "angle": 90, "drift": 0.5, "spin": 0.05},
    {"name": "Spinning from far away", "dist": (60, 100), "side": 45, "angle": 180, "drift": 1.0, "spin": 0.2},
    {"name": "Real astronaut rules", "dist": (60, 100), "side": 45, "angle": 180, "drift": 1.0, "spin": 0.2,
     "limits": REAL_LIMITS, "time": 180},
    {"name": "Around the station", "around": True, "angle": 180, "drift": 1.0, "spin": 0.2,
     "limits": REAL_LIMITS, "time": 300},
]


def random_start(level, rng=random):
    """Where the capsule begins: below the station (or anywhere around it on the last level), tilted, drifting and spinning."""
    L = LEVELS[level]
    if L.get("around"):
        while True:                      # anywhere 60-120 m away, as long as it's not inside the station
            d, b = rng.uniform(60, 120), rng.uniform(0, 2 * math.pi)
            x, y = d * math.cos(b), 6 + d * math.sin(b)
            if not any(x1 - 8 <= x <= x2 + 8 and y1 - 8 <= y <= y2 + 8 for x1, y1, x2, y2 in STATION + PANELS):
                break
    else:
        x, y = rng.uniform(-L["side"], L["side"]), -rng.uniform(*L["dist"])
    return {"x": x, "y": y, "vx": rng.uniform(-L["drift"], L["drift"]), "vy": rng.uniform(-L["drift"], L["drift"]),
            "a": math.radians(rng.uniform(-L["angle"], L["angle"])), "w": rng.uniform(-L["spin"], L["spin"]),
            "level": level}


def nose(s):
    return s["x"] - NOSE * math.sin(s["a"]), s["y"] + NOSE * math.cos(s["a"])


def inside_station(px, py):
    return any(x1 <= px <= x2 and y1 <= py <= y2 for x1, y1, x2, y2 in STATION)


def senses(s):
    """What the AI pilot can "see": 8 numbers, scaled to be roughly between -1 and 1."""
    nx, ny = nose(s)
    return [nx / 50.0, ny / 50.0, s["vx"] / 2.0, s["vy"] / 2.0,
            math.sin(s["a"]), math.cos(s["a"]), s["w"], s["fuel"] / 100.0]


def step(s, forward, side, turn):
    """Move the capsule forward one time step. Controls go from -1 to 1. Returns the thrusters actually firing."""
    if s["fuel"] <= 0:
        forward = side = turn = 0.0
    forward = max(-1.0, min(1.0, forward))
    side = max(-1.0, min(1.0, side))
    turn = max(-1.0, min(1.0, turn))
    push = forward * FORWARD_ACCEL * (REVERSE_FACTOR if forward < 0 else 1.0)
    ca, sa = math.cos(s["a"]), math.sin(s["a"])
    ax = -sa * push + ca * side * SIDE_ACCEL     # nose direction is (-sin a, cos a), right side is (cos a, sin a)
    ay = ca * push + sa * side * SIDE_ACCEL
    s["w"] += turn * TURN_ACCEL * DT
    s["a"] += s["w"] * DT
    s["vx"] += ax * DT
    s["vy"] += ay * DT
    s["x"] += s["vx"] * DT
    s["y"] += s["vy"] * DT
    s["fuel"] = max(0.0, s["fuel"] - (abs(forward) + 0.5 * abs(side) + 0.3 * abs(turn)) * FUEL_PER_SECOND * DT)
    s["t"] += DT
    return forward, side, turn


def tilt(s):
    """How far the nose is from pointing straight up, from -pi to pi."""
    return (s["a"] + math.pi) % (2 * math.pi) - math.pi


def limits(s):
    return LEVELS[s.get("level", 0)].get("limits", GAME_LIMITS)


def contact_scores(s):
    """When the nose touches the port, 5 checks: each 1.0 if within the limit, smaller if too fast, too far off or tilted."""
    nx, _ = nose(s)
    L = limits(s)
    return [min(1.0, limit / max(value, 1e-9)) for value, limit in
            ((max(0.0, s["vy"]), L["speed"]), (abs(nx), L["offset"]), (abs(s["vx"]), L["side_speed"]),
             (abs(tilt(s)), math.radians(L["angle"])), (abs(s["w"]), L["spin"]))]


def contact_quality(s):
    """Half the average of the 5 checks, half the worst one: getting better at any check earns points,
    and fixing the worst one earns the most."""
    q = contact_scores(s)
    return 0.5 * sum(q) / len(q) + 0.5 * min(q)


def max_time(s):
    return LEVELS[s.get("level", 0)].get("time", MAX_TIME)


def check(s):
    """Has anything happened? Returns None while still flying, or "docked", "bumped", "crashed", "lost" or "timeout"."""
    nx, ny = nose(s)
    if ny >= 0 and abs(nx) <= 3.0 and ny < 1.0:          # the nose reached the bottom of the docking module
        return "docked" if min(contact_scores(s)) >= 1.0 else "bumped"
    if inside_station(nx, ny) or inside_station(s["x"], s["y"]):
        return "crashed"
    if math.hypot(s["x"], s["y"]) > LOST_DISTANCE:
        return "lost"
    if s["t"] >= max_time(s):
        return "timeout"
    return None


def fly(brain, start, record=False):
    """One docking attempt. Returns (score, result, details). The score is what evolution uses to pick the best pilots."""
    s = dict(start, fuel=100.0, t=0.0)
    nx, ny = nose(s)
    d0 = max(1.0, math.hypot(nx, ny))
    dmin = d0
    path = []
    result = None
    while result is None:
        out = brain.think(senses(s))
        fired = step(s, out[0], out[1], out[2])
        nx, ny = nose(s)
        dmin = min(dmin, math.hypot(nx, ny))
        if record:      # x, y, angle, x speed, y speed, spin, the 3 thrusters, fuel
            path.append([round(s["x"], 3), round(s["y"], 3), round(s["a"], 4), round(s["vx"], 3), round(s["vy"], 3),
                         round(s["w"], 4), round(fired[0], 2), round(fired[1], 2), round(fired[2], 2), round(s["fuel"], 2)])
        result = check(s)
    nx, ny = nose(s)
    dist = math.hypot(nx, ny)
    speed = math.hypot(s["vx"], s["vy"])
    if result == "docked":            # 100 points, plus a bonus for saving fuel and time
        score = 100.0 + 20.0 * s["fuel"] / 100.0 + 10.0 * (1.0 - s["t"] / max_time(s))
    elif result == "bumped":          # hit the port, but too hard, off-center or tilted: 70 to 95 points
        score = 70.0 + 25.0 * contact_quality(s)
    else:                             # never reached the port: up to 65 points for getting close, slow and upright
        got_closer = 30.0 * (1.0 - min(1.0, dmin / d0))
        ended_well = 30.0 * math.exp(-dist / 8.0) / (1.0 + 3.0 * speed)
        upright = 5.0 * math.exp(-dist / 8.0) * max(0.0, math.cos(s["a"]))
        score = got_closer + ended_well + upright
        if result in ("crashed", "lost"):
            score *= 0.5
    details = {"result": result, "time": round(s["t"], 1), "fuel": round(s["fuel"], 1),
               "speed": round(speed, 2), "distance": round(dist, 1)}
    if record:
        details["path"] = path
    return score, result, details
