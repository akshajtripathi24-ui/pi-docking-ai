"""Pi Docking AI - a Raspberry Pi teaches itself to dock a capsule with a space station.

It trains all day and night (evolution + tiny neural networks, no extra packages needed),
and you watch it learn in your browser: replays, the whole swarm of pilots, then vs now, a look inside its brain,
charts, a race against it with a leaderboard, and phone alerts when it reaches a milestone.

Run in the background:  bash setup-autostart.sh   (see README.md)
Run by hand:            python3 server.py
Then open http://<your-pi>.local:8090  (or http://<your-pi-ip>:8090)
Works with Python 3.9 and newer. No packages to install.
"""
import json
import multiprocessing
import os
import secrets
import signal
import socket
import threading
import time
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

import brain
import sim
from trainer import Trainer, worker_setup

PORT = int(os.environ.get("DOCK_PORT", "8090"))     # the stock tracker uses 8000 and the ISS tracker 8080
HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
SETTINGS_FILE = os.path.join(HERE, "config.json")
LEADERBOARD_FILE = os.path.join(DATA, "leaderboard.json")
RESULTS = ("docked", "bumped", "crashed", "lost", "timeout")

DEFAULTS = {
    "workers": 3,           # how many of the Pi's 4 processor cores to use for training
    "max_temp": 75,         # °C. Training rests if the Pi gets this hot, and starts again when it's 8 °C cooler
    "paused": False,
    "population": 60,       # pilots per generation        } these four are used when you press
    "hidden": 12,           # hidden neurons in each brain  } "Start over", for experiments
    "mutation_rate": 0.15,  # share of weights changed in each child
    "mutation_amount": 0.3, # how big those changes are
    "alerts_on": True,      # phone alerts (ntfy) for the first docking and every level-up
    "ntfy_server": "https://ntfy.sh",
    "ntfy_topic": "",       # made up randomly the first time, so nobody can guess it
}


def load_settings():
    cfg = dict(DEFAULTS)
    try:
        with open(SETTINGS_FILE) as f:
            cfg.update(json.load(f))
    except (OSError, ValueError):
        pass
    if not cfg["ntfy_topic"]:
        cfg["ntfy_topic"] = "dock-" + secrets.token_hex(8)
        save_settings(cfg)
    return cfg


def save_settings(cfg):
    tmp = SETTINGS_FILE + ".tmp"
    with open(tmp, "w") as f:
        json.dump(cfg, f, indent=2)
    os.replace(tmp, SETTINGS_FILE)


def clamp(v, lo, hi, cast=float):
    return max(lo, min(hi, cast(v)))


# ---------------------------------------------------------------- phone alerts (ntfy, like the ISS tracker)
def send_ntfy(cfg, title, message, tags="rocket"):
    req = urllib.request.Request(cfg["ntfy_server"].rstrip("/") + "/" + cfg["ntfy_topic"], data=message.encode("utf-8"),
                                 method="POST", headers={"Title": title, "Tags": tags, "Priority": "high"})
    with urllib.request.urlopen(req, timeout=15) as r:
        return r.status


def milestone_alert(cfg):
    """Returns the function the trainer calls at every milestone."""
    link = "http://%s.local:%d" % (socket.gethostname(), PORT)

    def alert(milestones, gen, level):
        for m in milestones:
            if m.startswith("Generation"):          # "Generation 1" and "Generation 500" aren't worth a buzz
                continue
            if not (cfg["alerts_on"] and cfg["ntfy_topic"]):
                return
            title = "Level up!" if m.startswith("Mastered level") else m    # (the title can't have emoji)
            msg = "🛸 %s Generation %s. Watch it: %s" % (m, format(gen, ","), link)
            threading.Thread(target=lambda: _try_send(cfg, title, msg), daemon=True).start()
    return alert


def _try_send(cfg, title, msg):
    try:
        send_ntfy(cfg, title, msg, tags="rocket,tada")
    except Exception as e:
        print("couldn't send the phone alert:", e, flush=True)


# ---------------------------------------------------------------- race leaderboard
_board_lock = threading.Lock()


def read_board():
    try:
        with open(LEADERBOARD_FILE) as f:
            return json.load(f)
    except (OSError, ValueError):
        return {}


def add_to_board(entry):
    name = " ".join(str(entry.get("name", "")).split())[:20]
    if not name:
        raise ValueError("Type a name first.")
    if entry.get("result") not in RESULTS:
        raise ValueError("unknown result")
    level = clamp(entry.get("level", 0), 0, len(sim.LEVELS) - 1, int)
    row = {"name": name, "score": round(clamp(entry.get("score", 0), 0, 140), 1), "result": entry["result"],
           "time": round(clamp(entry.get("time", 0), 0, 400), 1), "fuel": round(clamp(entry.get("fuel", 0), 0, 100)),
           "date": int(time.time())}
    with _board_lock:
        board = read_board()
        rows = board.get(str(level), []) + [row]
        board[str(level)] = sorted(rows, key=lambda r: -r["score"])[:10]     # the top 10 for each level
        os.makedirs(DATA, exist_ok=True)
        tmp = LEADERBOARD_FILE + ".tmp"
        with open(tmp, "w") as f:
            json.dump(board, f)
        os.replace(tmp, LEADERBOARD_FILE)
    rank = next((i + 1 for i, r in enumerate(board[str(level)]) if r is row or r == row), None)
    return {"board": board, "rank": rank}


class Handler(BaseHTTPRequestHandler):
    trainer = None
    settings = None

    def log_message(self, *a):
        pass

    def _send(self, code, body, ctype="application/json"):
        data = body if isinstance(body, bytes) else json.dumps(body, separators=(",", ":")).encode()
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        url = urlparse(self.path)
        path, q = url.path, parse_qs(url.query)
        t = self.trainer
        try:
            if path in ("/", "/index.html"):
                with open(os.path.join(HERE, "index.html"), "rb") as f:
                    return self._send(200, f.read(), "text/html; charset=utf-8")
            if path == "/api/status":
                return self._send(200, dict(t.status(), workers=self.settings["workers"], max_temp=self.settings["max_temp"],
                                            alerts_on=self.settings["alerts_on"], ntfy_topic=self.settings["ntfy_topic"]))
            if path == "/api/swarm":
                which = "random" if q.get("which", ["latest"])[0] == "random" else "latest"
                r = t.swarm(which)
                return self._send(200, r) if r else self._send(400, {"error": "Wait for the next generation to finish."})
            if path == "/api/thenvsnow":
                level = clamp(q.get("level", [t.status()["level"]])[0], 0, len(sim.LEVELS) - 1, int)
                r = t.then_vs_now(level)
                return self._send(200, r) if r else self._send(400, {"error": "The AI hasn't finished its first generation yet."})
            if path == "/api/leaderboard":
                return self._send(200, {"board": read_board()})
            if path == "/api/history":
                return self._send(200, {"history": t.history_since(int(q.get("since", ["0"])[0]))})
            if path == "/api/replay":
                r = t.replay(q.get("id", ["latest"])[0])
                return self._send(200, r) if r else self._send(404, {"error": "No replay yet. Training is just starting."})
            if path == "/api/milestones":
                return self._send(200, {"milestones": t.milestones()})
            if path == "/api/config":        # the game's rules, so the page can draw it and you can fly it too
                return self._send(200, {
                    "dt": sim.DT, "forward": sim.FORWARD_ACCEL, "reverse": sim.REVERSE_FACTOR, "side": sim.SIDE_ACCEL,
                    "turn": sim.TURN_ACCEL, "fuel_rate": sim.FUEL_PER_SECOND, "nose": sim.NOSE, "lost": sim.LOST_DISTANCE,
                    "max_time": sim.MAX_TIME, "station": sim.STATION, "panels": sim.PANELS, "levels": sim.LEVELS,
                    "game_limits": sim.GAME_LIMITS, "inputs": brain.INPUTS, "outputs": brain.OUTPUTS,
                    "senses": brain.SENSE_NAMES, "controls": brain.CONTROL_NAMES})
            return self._send(404, {"error": "not found"})
        except Exception as e:
            print("error on", path, e, flush=True)
            return self._send(500, {"error": str(e)})

    def do_POST(self):
        path = urlparse(self.path).path
        t, cfg = self.trainer, self.settings
        try:
            n = int(self.headers.get("Content-Length") or 0)
            body = json.loads(self.rfile.read(n) or b"{}") if n else {}
            if path in ("/api/pause", "/api/resume"):
                t.paused = cfg["paused"] = path == "/api/pause"
                save_settings(cfg)
                return self._send(200, {"paused": t.paused})
            if path == "/api/challenge":
                c = t.challenge(clamp(body.get("level", 0), 0, len(sim.LEVELS) - 1, int))
                return self._send(200, c) if c else self._send(400, {"error": "The AI hasn't finished its first generation yet."})
            if path == "/api/reset":
                cfg.update(population=clamp(body.get("population", cfg["population"]), 10, 200, int),
                           hidden=clamp(body.get("hidden", cfg["hidden"]), 2, 32, int),
                           mutation_rate=clamp(body.get("mutation_rate", cfg["mutation_rate"]), 0.01, 1.0),
                           mutation_amount=clamp(body.get("mutation_amount", cfg["mutation_amount"]), 0.01, 2.0))
                save_settings(cfg)
                t.reset(cfg)
                return self._send(200, {"ok": True})
            if path == "/api/leaderboard":
                try:
                    return self._send(200, add_to_board(body))
                except ValueError as e:
                    return self._send(400, {"error": str(e)})
            if path == "/api/alerts":
                cfg["alerts_on"] = bool(body.get("alerts_on", cfg["alerts_on"]))
                topic = "".join(c for c in str(body.get("ntfy_topic", cfg["ntfy_topic"])).strip() if c.isalnum() or c in "-_")[:64]
                if topic:
                    cfg["ntfy_topic"] = topic
                save_settings(cfg)
                return self._send(200, {"alerts_on": cfg["alerts_on"], "ntfy_topic": cfg["ntfy_topic"]})
            if path == "/api/test-alert":
                send_ntfy(cfg, "Test from Pi Docking AI", "🛸 Your Pi can send you alerts! You'll get one when the AI docks for the first time and at every level-up.", "tada")
                return self._send(200, {"ok": True})
            if path == "/api/settings":
                cfg["workers"] = clamp(body.get("workers", cfg["workers"]), 1, max(1, os.cpu_count() or 4), int)
                cfg["max_temp"] = clamp(body.get("max_temp", cfg["max_temp"]), 50, 80, int)
                save_settings(cfg)
                return self._send(200, cfg)
            return self._send(404, {"error": "not found"})
        except Exception as e:
            print("error on", path, e, flush=True)
            return self._send(500, {"error": str(e)})


def main():
    cfg = load_settings()
    # The helper processes are started first, before any threads (that's the safe order on Linux)
    pool = multiprocessing.Pool(clamp(cfg["workers"], 1, os.cpu_count() or 4, int), initializer=worker_setup)
    trainer = Trainer(DATA, pool, cfg)
    trainer.on_milestone = milestone_alert(cfg)
    Handler.trainer, Handler.settings = trainer, cfg

    def stop(*_):              # save, stop the helper processes, then quit
        def finish():
            trainer.save()
            for p in multiprocessing.active_children():
                p.terminate()
            print("saved. bye!", flush=True)
            os._exit(0)
        threading.Thread(target=finish, daemon=True).start()
    signal.signal(signal.SIGTERM, stop)
    signal.signal(signal.SIGINT, stop)
    threading.Thread(target=trainer.run, daemon=True).start()
    server = ThreadingHTTPServer(("0.0.0.0", PORT), Handler)
    print(time.strftime("%Y-%m-%d %H:%M:%S"), "Pi Docking AI running on port", PORT, "using", cfg["workers"], "cores", flush=True)
    server.serve_forever()


if __name__ == "__main__":
    main()
