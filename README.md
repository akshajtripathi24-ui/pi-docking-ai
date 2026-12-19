# 🛸 Pi Docking AI

**🌐 Project page:** [akshajtripathi24-ui.github.io/pi-docking-ai](https://akshajtripathi24-ui.github.io/pi-docking-ai/) (train your own docking AI and race it, right in your browser)

A Raspberry Pi that **teaches itself to dock a space capsule with a space station**, with no human help and no training data. It practices day and night, and you watch it learn in your browser: from spinning wildly and crashing to gliding into the docking port at walking speed.

It uses **evolution** and **tiny neural networks**, written from scratch in plain Python. You only need the Pi. There are no packages to install and no extra hardware.

![Docked!](docs/images/docked.jpg)

## Features

- **🧠 Learns by itself:** generations of AI pilots try to dock. The best ones survive and have "children" with small random changes. Nobody tells it how to fly.
- **🚀 Real physics:** thrusters, momentum, spin and limited fuel. In space nothing slows you down, so you have to brake.
- **🎯 7 levels:** from a short final approach, to drifting and spinning from 100 m away, to real astronaut rules (touch the port at 0.1 m/s), to flying all the way around the station.
- **🌍 Realistic look:** a space station with solar arrays, radiators and docking lights, Earth turning below with clouds and city lights, thruster exhaust, and a capture animation when it docks.
- **👀 Watch it fly:** replays of the best pilot of each generation, with live readings.
- **🐝 Swarm:** watch every pilot of a generation fly at once.
- **🆚 Then vs now:** generation 1 and today's champion, side by side.
- **🎥 Docking camera:** the view from the capsule's nose, with a crosshair and a docking target, like real astronauts use.
- **📼 Highlight reel:** replays of the big moments: generation 1, the first docking ever, every level-up.
- **🧠 See inside its brain:** a live picture of the neural network, with neurons lighting up as it flies.
- **🎮 Race the AI:** fly the capsule yourself with the keyboard (or buttons on a phone) against the AI's ghost. Can you beat it?
- **🏆 Leaderboard:** the top 10 race scores for each level, saved on the Pi.
- **📱 Phone alerts:** your phone buzzes when it docks for the first time and at every level-up.
- **🔊 Sound effects:** thrusters, the docking clunk, crashes and warning beeps, all made by code.
- **📈 Charts:** its score and docking rate over every generation, with each level-up marked.
- **🧪 Experiments:** change the number of neurons, the population or the mutations, start over, and see what happens.
- **Runs by itself:** starts when the Pi boots, saves its progress, rests if the Pi gets too hot, and runs next to your other Pi projects.

## 👉 New here? Start with the checklist

**[0. Start here: the whole project, step by step](docs/00-start-here.md)**

## Step-by-step guides

| # | Guide | What you'll learn |
|---|---|---|
| 0 | [**Start here**](docs/00-start-here.md) | The whole project as one checklist |
| 1 | [Install it](docs/01-install.md) | Download, auto-start, open the website, update, uninstall |
| 2 | [How the AI learns](docs/02-how-the-ai-learns.md) | Neural networks and evolution, explained simply |
| 3 | [The game](docs/03-the-game.md) | The physics, the levels, the scoring, and how to race the AI |
| 4 | [Experiments](docs/04-experiments.md) | Things to change and test, like a real AI researcher |
| 5 | [Troubleshooting](docs/05-troubleshooting.md) | Every problem we've seen and how to fix it |
| 6 | [Build log: problems we hit](docs/06-build-log.md) | The real problems that came up while building this, and how they were fixed |
| 7 | [More ways to watch (and play)](docs/07-more-ways-to-watch.md) | Swarm, then vs now, the docking camera, the leaderboard, phone alerts and sound |

## What you need
| Part | Why | Where to get it |
|---|---|---|
| **Raspberry Pi 4 (4 GB)** | It trains on 3 of the Pi 4's 4 cores, at low priority. | [Raspberry Pi 4 ↗](https://www.raspberrypi.com/products/raspberry-pi-4-model-b/) |
| **32GB microSD card** | Raspberry Pi OS, the code and the saved brains | [Raspberry Pi SD cards ↗](https://www.raspberrypi.com/products/sd-cards/) |
| Official 15 W power supply | The USB-C one made for the Pi 4. It runs all day and night. | [15 W power supply ↗](https://www.raspberrypi.com/products/type-c-power-supply/) |
| Case with a fan | It works the Pi hard, so the fan matters. Training rests if the Pi gets hotter than 75 °C. | [Pi 4 case with fan ↗](https://www.amazon.com/s?k=Raspberry+Pi+4+case+with+fan) |
| Heatsinks | Small stick-on heatsinks for the chips | [Pi 4 heatsinks ↗](https://www.amazon.com/s?k=Raspberry+Pi+4+heatsink+set) |
| Micro-HDMI cable | To plug the Pi 4 into a screen (first start only, if you skip Wi-Fi and SSH in Raspberry Pi Imager) | [Micro-HDMI cable ↗](https://www.raspberrypi.com/products/micro-hdmi-to-standard-hdmi-a-cable/) |
| Home Wi-Fi | To watch it learn from any phone, tablet or computer |  |

*Links: the official page for Raspberry Pi parts. The small parts are made by lots of brands, so those links are a store search: any brand works.*

### 🧰 Or buy it as a kit
- [CanaKit Raspberry Pi 4 Starter Kit (4 GB) ↗](https://www.canakit.com/raspberry-pi-4-starter-kit.html): a Raspberry Pi 4 (4 GB), a 32GB microSD card, a case with a fan, heatsinks, a 3.5 A power supply and a micro-HDMI cable: everything on this list.

*Kits change what's inside from time to time, so check the listing before you buy.*

## Quick install (if your Pi is already set up)

Run these on the Pi, one line at a time:

```bash
sudo apt update
sudo apt install -y git
git clone https://github.com/akshajtripathi24-ui/pi-docking-ai ~/dockingai
cd ~/dockingai
bash setup-autostart.sh
```

Then open **http://raspberrypi.local:8090** (or `http://YOUR-PI-IP:8090`) in a browser.

**Update later:** `cd ~/dockingai && git pull && sudo systemctl restart dockingai` (training continues where it left off).

It uses port **8090**, so it runs on the same Pi as the [Pi Stock Tracker](https://github.com/akshajtripathi24-ui/pi-stock-tracker) (port 8000) and the [Pi Space Station Tracker](https://github.com/akshajtripathi24-ui/pi-space-station-tracker) (port 8080).

## Good to know

- **It works the Pi hard.** By default it uses 3 of the Pi 4's 4 processor cores, at low priority so your other projects stay quick. A case with a fan or heatsink is a good idea. If the Pi gets hotter than 75 °C, training rests until it cools down.
- **No internet needed** once it's installed, and it doesn't collect any personal information.
- **Keep it on your home network.** Don't forward ports on your router. Anyone who can open the page can pause it or start it over.
- The physics is simplified: there's no gravity or orbit effects, and the station doesn't move. It's a student learning project, not affiliated with NASA.

## Files

| File | What it is |
|---|---|
| `server.py` | Starts everything: the trainer and the website |
| `trainer.py` | Evolution: runs each generation, picks the best pilots, makes their children, moves up levels, saves progress |
| `brain.py` | The tiny neural network (8 senses → 12 hidden neurons → 3 thrusters) |
| `sim.py` | The game: the capsule, the station, the physics, the levels and the scoring |
| `index.html` | The website: replays, race mode, the brain picture and the charts |
| `setup-autostart.sh` | Makes it start by itself when the Pi boots |
| `docs/images/` | Screenshots for this page |
| `data/` | Made on your Pi: the population, the history (`history.csv`), the replays and the leaderboard. Never uploaded to GitHub |

## License

MIT. See [LICENSE](LICENSE).
