
#!/bin/bash

echo "Stopping old Weston and Waydroid..."

waydroid session stop 2>/dev/null || true
sudo systemctl restart waydroid-container

pkill -f "weston.*Vsoblta" || true

sudo powerprofilesctl set performance 2>/dev/null || true

sleep 1

echo "Starting Weston..."

weston --socket=Vsoblta --width=1280 --height=720 > weston.log 2>&1 &
WESTON_PID=$!

export WAYLAND_DISPLAY=Vsoblta

sleep 3

echo "Starting Waydroid session..."

waydroid session start &
sleep 3
waydroid prop set ro.hardware.egl swiftshader
waydroid prop set ro.hardware.gralloc default
waydroid prop set ro.hardware.vulkan pastel 2>/dev/null || true

sleep 3

echo "Starting Android..."

waydroid app launch com.roblox.client

sleep 7.5

waydroid app launch com.roblox.client # for somereason you need run 3 times to load android

sleep 5

echo "Launching Roblox..."

waydroid app launch com.roblox.client

echo "Finished!"

sleep 100000000000

