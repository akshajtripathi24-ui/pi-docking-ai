# 0. Start here: the whole project, step by step

Follow these steps in order. Each one has a **✅ You're done when…** check.

**Time:** about 15 minutes to install. Then the AI needs a few hours to learn everything, but you can watch from the first minute.
**You need:** a Raspberry Pi 4 (a Pi 3 or 5 works too) that's already set up with Raspberry Pi OS, and a computer or phone on the same Wi-Fi. If your Pi isn't set up yet, follow [Get your Raspberry Pi ready](https://github.com/akshajtripathi24-ui/pi-space-station-tracker/blob/main/docs/01-prepare-the-pi.md) from the Space Station Tracker first.

---

**Step 1. Connect to your Pi** over SSH from your computer (or open the Terminal on the Pi itself).
✅ You're done when you see a prompt like `pi@raspberrypi:~ $`.

**Step 2. Check the Pi has internet** (only needed to download the project):
```bash
ping -c 3 github.com
```
✅ You're done when you see 3 lines with `time=`.

**Step 3. Install git and download the project.**
```bash
sudo apt update
sudo apt install -y git
git clone https://github.com/akshajtripathi24-ui/pi-docking-ai ~/dockingai
cd ~/dockingai
```
✅ You're done when `ls` shows `server.py`, `index.html` and `setup-autostart.sh`.

**Step 4. Start it, and make it start by itself.** There's nothing else to install!
```bash
bash setup-autostart.sh
```
✅ You're done when it says `Done!` and `systemctl is-active dockingai` says `active`.

**Step 5. Open the website.** On any device on your Wi-Fi, open **http://raspberrypi.local:8090**. If that doesn't load, run `hostname -I` on the Pi and open `http://THAT-IP:8090`.
✅ You're done when you see the station and a capsule flying (badly!), and the generation number counting up.

**Step 6. Watch it learn.** Leave it running. Come back in 30 minutes, then in a few hours. Check the **📼 Highlight reel** for the first docking.
✅ You're done when the **First docking** box shows a generation number.

**Step 7. Race it!** Press **🎮 Race the AI**, pick level 2 and press **Start race**. Use the arrow keys (or the buttons on a phone), and the docking camera in the corner. Then save your score to the leaderboard.
✅ You're done when you've docked once. It's harder than it looks!

**Step 8 (optional). Phone alerts.** In the **📱 Phone alerts** box, copy the topic into the ntfy app and press **Send a test**. See [7. More ways to watch](07-more-ways-to-watch.md#-phone-alerts).
✅ You're done when your phone buzzes.

**Step 9 (optional). Experiment.** Read [4. Experiments](04-experiments.md) and test your own ideas.

---

**Stuck?** See [5. Troubleshooting](05-troubleshooting.md). Curious what went wrong while building it? See the [build log](06-build-log.md).
