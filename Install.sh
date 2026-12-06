#!/bin/bash
# idk if will worked i aleay install so is untested

sudo apt install -y curl ca-certificates lzip unzip git python3 python3-venv python3-pip
curl -fsSL https://repo.waydro.id | sudo bash
sudo apt install -y waydroid
sudo waydroid init -f
tmp=$(mktemp -d)
git clone --depth 1 https://github.com/casualsnek/waydroid_script "$tmp/waydroid_script"
cd "$tmp/waydroid_script"
python3 -m venv venv
venv/bin/pip install -r requirements.txt
sudo venv/bin/python3 main.py install libhoudini
waydroid session stop || true
sudo systemctl restart waydroid-container
