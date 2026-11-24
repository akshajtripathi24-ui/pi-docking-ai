#!/bin/bash
# Makes Pi Docking AI start automatically whenever the Pi boots,
# and restart by itself if it ever crashes. Training picks up where it left off.
set -e
DIR="$(cd "$(dirname "$0")" && pwd)"
PY="$(command -v python3)"

sudo tee /etc/systemd/system/dockingai.service > /dev/null << SERVICE
[Unit]
Description=Pi Docking AI
After=network.target

[Service]
User=$USER
WorkingDirectory=$DIR
ExecStart=$PY $DIR/server.py
Restart=always
RestartSec=10
TimeoutStopSec=20
Environment=PYTHONUNBUFFERED=1

[Install]
WantedBy=multi-user.target
SERVICE

sudo systemctl daemon-reload
sudo systemctl enable dockingai
sudo systemctl restart dockingai
echo
echo "Done! Pi Docking AI is now training in the background and starts on boot."
echo "Open:          http://$(hostname).local:8090"
echo "    (or use the Pi's IP address:  http://YOUR-PI-IP:8090  - find it with: hostname -I)"
echo "See its log:   journalctl -u dockingai -f"
echo "Stop it:       sudo systemctl stop dockingai"
echo "Turn off auto: sudo systemctl disable --now dockingai"
