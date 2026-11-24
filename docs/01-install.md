# 1. Install it

Run every command on the Pi (over SSH, or in the Pi's own Terminal). One line at a time.

## Install
```bash
sudo apt update
sudo apt install -y git
git clone https://github.com/akshajtripathi24-ui/pi-docking-ai ~/dockingai
cd ~/dockingai
bash setup-autostart.sh
```

| Command | What it does |
|---|---|
| `sudo apt update` | Gets the latest list of software for the Pi |
| `sudo apt install -y git` | Installs git, which downloads code from GitHub |
| `git clone … ~/dockingai` | Downloads this project into a folder called `dockingai` |
| `cd ~/dockingai` | Moves into that folder |
| `bash setup-autostart.sh` | Starts training in the background and makes it start whenever the Pi boots |

There's no `pip install` step: it only uses what comes with Python.

## Open it
On any device on your Wi-Fi, open **http://raspberrypi.local:8090**. If that doesn't work, run `hostname -I` on the Pi and open `http://THAT-IP:8090`.

You can also put it on your phone's home screen: in Safari tap **Share → Add to Home Screen**, or in Chrome tap **⋮ → Add to Home screen**.

## Useful commands
```bash
systemctl is-active dockingai          # is it running? (should say: active)
journalctl -u dockingai -n 30          # the last 30 lines of its log
journalctl -u dockingai -f             # watch the log live (Ctrl+C to stop watching)
sudo systemctl restart dockingai       # restart it (training continues where it left off)
vcgencmd measure_temp                  # how hot the Pi is
```

## Update to the newest version
```bash
cd ~/dockingai && git pull && sudo systemctl restart dockingai
```
Training continues where it left off. It saves when it stops, and every 5 minutes.

## Running next to your other projects
It uses port **8090**. The Pi Stock Tracker uses 8000 and the Space Station Tracker uses 8080, so all three can run at once. Training uses 3 of the 4 processor cores at **low priority**, so the other projects still get the processor first when they need it.

To use fewer cores, change **Processor cores to use** in the **🧪 Experiments** box, press **Save**, then run `sudo systemctl restart dockingai`.

## Uninstall
```bash
sudo systemctl disable --now dockingai
sudo rm /etc/systemd/system/dockingai.service
rm -rf ~/dockingai
```

## Problems?
| Problem | Fix |
|---|---|
| `fatal: destination path '…dockingai' already exists` | It's already installed. Use the update command above. |
| `Could not resolve host: github.com` | The Pi isn't connected to the internet. Reconnect the Wi-Fi, then try again. |
| The page doesn't load | Check `systemctl is-active dockingai`, then see [Troubleshooting](05-troubleshooting.md). |

**Next:** [2. How the AI learns](02-how-the-ai-learns.md)
