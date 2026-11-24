"""Pi Docking AI - a Raspberry Pi teaches itself to dock a capsule with a space station.

It trains all day and night (evolution + tiny neural networks, no extra packages needed),
and you watch it learn in your browser: replays, charts, a look inside its brain, and a race against it.

Run in the background:  bash setup-autostart.sh   (see README.md)
Run by hand:            python3 server.py
Then open http://<your-pi>.local:8090  (or http://<your-pi-ip>:8090)
Works with Python 3.9 and newer. No packages to install.
"""
import json
import multiprocessing
import os
import signal
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

import brain
import sim
from trainer import Trainer, worker_setup

PORT = int(os.environ.get("DOCK_PORT", "8090"))     # the stock tracker uses 8000 and the ISS tracker 8080
HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
SETTINGS_FILE = os.path.join(HERE, "config.json")

DEFAULTS = {
    "workers": 3,           # how many of the Pi's 4 processor cores to use for training
    "max_temp": 75,         # °C. Training rests if the Pi gets this hot, and starts again when it's 8 °C cooler
    "paused": False,
    "population": 60,       # pilots per generation        } these four are used when you press
    "hidden": 12,           # hidden neurons in each brain  } "Start over", for experiments
    "mutation_rate": 0.15,  # share of weights changed in each child
    "mutation_amount": 0.3, # how big those changes are
}


def load_settings():
    cfg = dict(DEFAULTS)
    try:
        with open(SETTINGS_FILE) as f:
            cfg.update(json.load(f))
    except (OSError, ValueError):
        pass
    return cfg


def save_settings(cfg):
    tmp = SETTINGS_FILE + ".tmp"
    with open(tmp, "w") as f:
        json.dump(cfg, f, indent=2)
    os.replace(tmp, SETTINGS_FILE)


def clamp(v, lo, hi, cast=float):
    return max(lo, min(hi, cast(v)))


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
                return self._send(200, dict(t.status(), workers=self.settings["workers"], max_temp=self.settings["max_temp"]))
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
