#!/bin/bash

# Set display
export DISPLAY=${DISPLAY:-:0}

echo "Starting Chrome"

# IMPORTANT: if you change this, you should also change it in `start_chrome_and_persist.sh`
/usr/bin/google-chrome-stable \
    --no-first-run \
    --no-default-browser-check \
    --password-store=basic \
    --remote-debugging-port=9224 \
    --user-data-dir=/var/lib/chrome \
    --force-device-scale-factor=0.8 \
    --window-size=1280,960 \
    --window-position=0,60 \
    --disable-gpu \
    --hide-crash-restore-bubble

echo "Chrome started"