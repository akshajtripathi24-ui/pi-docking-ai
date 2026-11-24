# 5. Troubleshooting

**First, three checks that fix most problems:**
```bash
systemctl is-active dockingai          # should say: active
journalctl -u dockingai -n 30          # the last 30 lines of the log
sudo systemctl restart dockingai       # restart it (it keeps its progress)
```

## Installing and running
| Problem | Fix |
|---|---|
| `Unit dockingai.service not found` | Auto-start isn't set up. Run `cd ~/dockingai && bash setup-autostart.sh`. |
| `Address already in use` | Something else uses port 8090, or a second copy is running. Run `sudo systemctl stop dockingai; pkill -f dockingai/server.py; sudo systemctl start dockingai`. |
| `Could not resolve host: github.com` | The Pi isn't connected to the internet. Reconnect the Wi-Fi. |
| `fatal: destination path … already exists` | It's already installed. Update with `cd ~/dockingai && git pull && sudo systemctl restart dockingai`. |

## The website
| Problem | Fix |
|---|---|
| `raspberrypi.local` doesn't load | Use the IP address: run `hostname -I` on the Pi and open `http://THAT-IP:8090`. Don't forget `:8090`. |
| "Waiting for the first generation…" for a long time | The first generation takes a few seconds. If it never changes, check the log. |
| The badge says **🌡️ Cooling down** | The Pi got hotter than the limit (75 °C), so training is resting. It starts again when it's 8 °C cooler. A case with a fan helps. Check with `vcgencmd measure_temp`. |
| The badge says **⏸ Paused** | Press **▶️ Resume training** at the top. |
| The keys don't fly the capsule in Race mode | Click on the game first, and make sure you pressed **Start race**. If you were typing your name, click the game again. |
| No sound | Press **🔇 Sound off** at the top to turn it on, and check the volume. Browsers only play sound after you've clicked the page once. |
| No phone alerts | Check the topic in the ntfy app matches the page exactly, that **Send milestone alerts** is ticked, and press **Send a test**. The Pi needs internet for alerts. |
| The swarm or then vs now says "Wait for the next generation" | Right after a restart, it needs one generation to finish first. Try again in a few seconds. |
| The page looks slow or choppy on an old phone | The realistic graphics take some work. Try a laptop, or turn off the docking camera. |

## Training
| Problem | Fix |
|---|---|
| The score chart goes down sometimes | Normal. Every generation gets new starting spots, and some are harder. Look at the trend. |
| It's been stuck on a level for a long time | Normal for levels 5 and 7. Give it time: hours, not minutes. Evolution is slow but steady. |
| It got worse after **Start over** with new settings | That's the experiment working! Some settings really are worse. See [4. Experiments](04-experiments.md). |
| My other Pi projects feel slow | Use fewer cores: in **🧪 Experiments**, set **Processor cores to use** to 2, press **Save**, then `sudo systemctl restart dockingai`. |
| The Pi lost power | No problem. It saves every 5 minutes, so at most you lose a few minutes of training. |

Found a problem that isn't here? It might be in the [build log](06-build-log.md).
