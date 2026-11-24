"""Evolution: the trainer that makes the AI pilots better, one generation at a time.

Each generation:
  1. Every pilot in the population tries to dock from the same few starting positions.
  2. The pilots are ranked by their score.
  3. The best few go to the next generation unchanged (the "elite").
  4. The rest of the next generation are children of good pilots: mixed brains plus small random changes.
When the best pilot docks every time, 3 generations in a row, the AI moves up a level.
"""
import json
import os
import random
import signal
import threading
import time

import sim
from brain import Brain

TRIES = 4             # starting positions per generation (the same ones for every pilot, to be fair)
SAVE_EVERY = 300      # seconds between full saves. (Saving less often is kinder to the Pi's SD card.)


def evaluate(job):
    """Runs in a helper process: one pilot tries every starting position."""
    weights, hidden, starts = job
    b = Brain(weights, hidden)
    total, docked = 0.0, 0
    for st in starts:
        score, result, _ = sim.fly(b, st)
        total += score
        docked += result == "docked"
    return total / len(starts), docked


def fly_compact(job):
    """Runs in a helper process: one pilot flies, and a short version of its path comes back (for the swarm view)."""
    weights, hidden, start = job
    score, result, details = sim.fly(Brain(weights, hidden), start, record=True)
    path = details["path"]
    every = max(1, len(path) // 300)                  # at most about 300 points per pilot
    pts = path[::every] + ([path[-1]] if (len(path) - 1) % every else [])
    return {"result": result, "score": round(score, 1), "every": every,
            "path": [[round(p[0], 2), round(p[1], 2), round(p[2], 3), round(p[6], 1)] for p in pts]}


def worker_setup():
    """Runs once in each helper process."""
    try:
        os.nice(10)   # low priority, so the Pi's other projects (like the ISS tracker) stay quick
    except OSError:
        pass
    signal.signal(signal.SIGINT, signal.SIG_IGN)                   # Ctrl+C is handled by the main program
    signal.signal(signal.SIGTERM, lambda *_: os._exit(0))          # when told to stop, stop quietly


def pi_temperature():
    """The Pi's CPU temperature in °C, or None on computers that don't have this file."""
    try:
        with open("/sys/class/thermal/thermal_zone0/temp") as f:
            return round(int(f.read().strip()) / 1000, 1)
    except (OSError, ValueError):
        return None


def _write_json(path, obj):
    tmp = path + ".tmp"
    with open(tmp, "w") as f:
        json.dump(obj, f, separators=(",", ":"))
    os.replace(tmp, path)


def _read_json(path, default):
    try:
        with open(path) as f:
            return json.load(f)
    except (OSError, ValueError):
        return default


class Trainer:
    def __init__(self, data_dir, pool, settings):
        self.dir = data_dir
        os.makedirs(data_dir, exist_ok=True)
        self.state_file = os.path.join(data_dir, "training.json")    # the population and counters
        self.replay_file = os.path.join(data_dir, "replays.json")    # milestone replays
        self.history_file = os.path.join(data_dir, "history.csv")    # one short line per generation
        self.pool = pool
        self.settings = settings
        self.lock = threading.Lock()          # protects the numbers the web page reads
        self.gen_lock = threading.Lock()      # only one generation (or a reset) at a time
        self.rng = random.Random()
        self.paused = settings.get("paused", False)
        self.hot = False
        self.speed = []              # recent seconds per generation
        self.last = None             # the pilots of the newest generation and where they started (for the swarm view)
        self.swarm_cache = {}
        self.on_milestone = None     # set by server.py, to send phone alerts
        self.state = _read_json(self.state_file, None)
        self.replays = _read_json(self.replay_file, {"latest": None, "milestones": []})
        self.saved_at = time.time()
        if not self.state or not self.state.get("population"):
            self.reset(settings)
        else:
            self.history = self._load_history()

    # ------------------------------------------------------------ starting over
    def reset(self, settings):
        """A brand-new population of random brains. All progress is erased."""
        hidden = int(settings.get("hidden", 12))
        pop = int(settings.get("population", 60))
        with self.gen_lock, self.lock:
            self.state = {"gen": 0, "level": 0, "streak": 0, "mastered": False, "hidden": hidden,
                          "population_size": pop, "mutation_rate": float(settings.get("mutation_rate", 0.15)),
                          "mutation_amount": float(settings.get("mutation_amount", 0.3)),
                          "population": [Brain(hidden=hidden, rng=self.rng).w for _ in range(pop)],
                          "attempts": 0, "best_ever": 0.0, "first_dock_gen": None,
                          "level_ups": [], "train_seconds": 0.0, "started": time.time()}
            self.replays = {"latest": None, "milestones": []}
            self.history = []
            with open(self.history_file, "w") as f:
                f.write("generation,level,best_score,average_score,champion_docked_of_4,percent_of_all_attempts_docked\n")
            self._save(replays=True)

    def _load_history(self):
        out = []
        try:
            with open(self.history_file) as f:
                for line in f.readlines()[1:]:
                    v = line.strip().split(",")
                    if len(v) == 6:
                        out.append([int(v[0]), int(v[1]), float(v[2]), float(v[3]), int(v[4]), float(v[5])])
        except (OSError, ValueError):
            pass
        return [h for h in out if h[0] <= self.state["gen"]]     # (in case the Pi lost power before a full save)

    def _save(self, replays=False):
        st = dict(self.state, population=[[round(x, 6) for x in w] for w in self.state["population"]])
        _write_json(self.state_file, st)
        if replays:
            _write_json(self.replay_file, self.replays)
        self.saved_at = time.time()

    def save(self):
        """Called when the tracker is stopped, so no progress is lost."""
        if self.lock.acquire(timeout=5):
            try:
                self._save(replays=True)
            finally:
                self.lock.release()

    # ------------------------------------------------------------ the main loop
    def run(self):
        while True:
            temp = pi_temperature()
            limit = float(self.settings.get("max_temp", 75))
            if temp is not None:            # rest if the Pi is getting hot, until it cools down 8 °C
                self.hot = temp >= limit or (self.hot and temp > limit - 8)
            if self.paused or self.hot:
                time.sleep(2)
                continue
            try:
                with self.gen_lock:
                    self.generation()
            except Exception as e:
                print("training error:", e, flush=True)
                time.sleep(10)

    def generation(self):
        t0 = time.time()
        st = self.state
        level = st["level"]
        starts = [sim.random_start(level, self.rng) for _ in range(TRIES)]
        hidden = st["hidden"]
        results = self.pool.map(evaluate, [(w, hidden, starts) for w in st["population"]])
        order = sorted(range(len(results)), key=lambda i: -results[i][0])
        best_i = order[0]
        best, champ_docked = results[best_i]
        avg = sum(r[0] for r in results) / len(results)
        all_docked = sum(r[1] for r in results)
        self.last = {"population": st["population"], "start": starts[0], "level": level, "gen": st["gen"] + 1, "hidden": hidden}
        champion = Brain(st["population"][best_i], hidden)
        score, result, details = sim.fly(champion, starts[0], record=True)   # a replay to watch
        gen = st["gen"] + 1
        replay = {"id": "gen%d" % gen, "gen": gen, "level": level, "result": result, "score": round(score, 1),
                  "time": details["time"], "fuel": details["fuel"], "start": starts[0], "hidden": hidden,
                  "weights": [round(x, 5) for x in champion.w], "path": details["path"]}

        # who survives, and the children of the best pilots
        ranked = [st["population"][i] for i in order]
        elite = max(2, len(ranked) // 10)
        parents = ranked[:max(4, len(ranked) // 3)]
        pick = lambda: min(self.rng.sample(range(len(parents)), 3))        # a contest of 3: the best one wins
        new = ranked[:elite]
        while len(new) < len(ranked):
            mom = Brain(parents[pick()], hidden)
            dad = Brain(parents[pick()], hidden) if self.rng.random() < 0.5 else None
            new.append(mom.child(dad, st["mutation_rate"], st["mutation_amount"], self.rng).w)

        milestones = []
        with self.lock:
            st["population"] = new
            st["gen"] = gen
            st["attempts"] += len(results) * TRIES
            st["best_ever"] = max(st["best_ever"], best)
            row = [gen, level, round(best, 1), round(avg, 1), champ_docked,
                   round(100.0 * all_docked / (len(results) * TRIES), 1)]
            self.history.append(row)
            with open(self.history_file, "a") as f:
                f.write(",".join(str(v) for v in row) + "\n")
            if gen == 1:
                milestones.append("Generation 1: no idea what it's doing")
            if all_docked and st["first_dock_gen"] is None:
                st["first_dock_gen"] = gen
                milestones.append("First docking ever!")
            st["streak"] = st["streak"] + 1 if champ_docked == TRIES else 0
            if st["streak"] >= 3:
                st["streak"] = 0
                if level < len(sim.LEVELS) - 1:
                    st["level"] = level + 1
                    st["level_ups"].append([gen, level + 1])
                    milestones.append("Mastered level %d: %s" % (level + 1, sim.LEVELS[level]["name"]))
                elif not st["mastered"]:
                    st["mastered"] = True
                    milestones.append("Mastered every level!")
            if gen % 500 == 0:
                milestones.append("Generation %d" % gen)
            st["train_seconds"] += time.time() - t0
            self.replays["latest"] = replay
            for title in milestones:
                self.replays["milestones"].append(dict(replay, title=title))
            self.replays["milestones"] = self._trim(self.replays["milestones"])
            if milestones or time.time() - self.saved_at > SAVE_EVERY:
                self._save(replays=bool(milestones))
        self.speed = (self.speed + [time.time() - t0])[-20:]
        if milestones and self.on_milestone:
            try:
                self.on_milestone(milestones, gen, level)
            except Exception as e:
                print("milestone alert failed:", e, flush=True)

    @staticmethod
    def _trim(ms):
        """Keep every special milestone, but only the last 10 "Generation N" ones."""
        plain = [m for m in ms if m["title"].startswith("Generation ") and ":" not in m["title"]]
        drop = {id(m) for m in plain[:-10]}
        return [m for m in ms if id(m) not in drop]

    # ------------------------------------------------------------ for the web page
    def status(self):
        with self.lock:
            st = self.state
            hist = self.history[-20:]
            per_gen = sum(self.speed) / len(self.speed) if self.speed else None
            return {"gen": st["gen"], "level": st["level"], "levels": [l["name"] for l in sim.LEVELS],
                    "streak": st["streak"], "mastered": st["mastered"], "attempts": st["attempts"],
                    "best_ever": round(st["best_ever"], 1), "first_dock_gen": st["first_dock_gen"],
                    "recent_success": round(sum(h[4] for h in hist) / (len(hist) * TRIES) * 100) if hist else 0,
                    "train_seconds": round(st["train_seconds"]), "started": st["started"],
                    "gens_per_min": round(60 / per_gen, 1) if per_gen else None,
                    "paused": self.paused, "hot": self.hot, "temp": pi_temperature(),
                    "population": len(st["population"]), "hidden": st["hidden"],
                    "mutation_rate": st["mutation_rate"], "mutation_amount": st["mutation_amount"],
                    "latest": self.replays["latest"]["id"] if self.replays["latest"] else None,
                    "level_ups": st["level_ups"]}

    def history_since(self, since=0):
        with self.lock:
            return [h for h in self.history if h[0] > since]

    def replay(self, rid):
        with self.lock:
            if rid == "latest":
                return self.replays["latest"]
            return next((m for m in self.replays["milestones"] if m["id"] + ":" + m["title"] == rid or m["id"] == rid), None)

    def milestones(self):
        with self.lock:
            return [{"key": m["id"] + ":" + m["title"], "title": m["title"], "gen": m["gen"], "level": m["level"],
                     "result": m["result"]} for m in self.replays["milestones"]]

    def swarm(self, which="latest"):
        """Every pilot of the newest generation flying from the same spot. which="random": brand-new random brains,
        just like generation 1, from the same spot (for comparing)."""
        last = self.last
        if not last:
            return None
        key = (which, last["gen"])
        if key not in self.swarm_cache:
            if which == "random":
                rng = random.Random(1)
                pop = [Brain(hidden=last["hidden"], rng=rng).w for _ in last["population"]]
            else:
                pop = last["population"]
            pilots = self.pool.map(fly_compact, [(w, last["hidden"], last["start"]) for w in pop])
            self.swarm_cache = {key: {"gen": last["gen"], "level": last["level"], "which": which, "start": last["start"], "pilots": pilots}}
        return self.swarm_cache[key]

    def pilot_for(self, level):
        """The best pilot for a level: the one that mastered it (if it has), otherwise the newest champion.
        (After lots of practice on level 7, the newest one flies slowly, because level 7 gives it more time.)"""
        with self.lock:
            latest = self.replays["latest"]
            if level < self.state["level"]:
                m = next((m for m in self.replays["milestones"] if m["title"].startswith("Mastered level %d:" % (level + 1))), None)
                if m:
                    return m
            return latest

    def then_vs_now(self, level):
        """Generation 1's best pilot and today's champion, flying from the same starting spot."""
        latest = self.pilot_for(level)
        with self.lock:
            first = next((m for m in self.replays["milestones"] if m["gen"] == 1), None)
        if not latest:
            return None
        start = sim.random_start(level, self.rng)
        out = {"start": start, "level": level}
        for name, rep in (("then", first), ("now", latest)):
            if rep is None:
                continue
            score, result, details = sim.fly(Brain(rep["weights"], rep["hidden"]), start, record=True)
            out[name] = {"gen": rep["gen"], "score": round(score, 1), "result": result, "time": details["time"],
                         "fuel": details["fuel"], "path": details["path"]}
        return out

    def challenge(self, level):
        """A starting position for "Race the AI", and how the current champion flies it."""
        latest = self.pilot_for(level)
        if not latest:
            return None
        start = sim.random_start(level, self.rng)
        champ = Brain(latest["weights"], latest["hidden"])
        score, result, details = sim.fly(champ, start, record=True)
        return {"start": start, "level": level, "gen": latest["gen"], "score": round(score, 1), "result": result,
                "time": details["time"], "weights": latest["weights"], "hidden": latest["hidden"], "path": details["path"]}
