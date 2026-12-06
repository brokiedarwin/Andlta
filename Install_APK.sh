#!/bin/bash
weston --socket=testwaydroid --width=1280 --height=720 &
export WAYLAND_DISPLAY=testwaydroid
sleep 3
waydroid session start &
sleep 3
read -p "Enter APK path: " APK_PATH
waydroid app install $APK_PATH
