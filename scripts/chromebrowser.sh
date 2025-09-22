#!/bin/bash
# Enhanced Chrome launcher for AI scraping with extension support

CHROME_BIN=${CHROME_BIN:-google-chrome}
PROFILE_DIR=${PROFILE_DIR:-$(pwd)/chrome-profile}
EXTENSION_DIR=${EXTENSION_DIR:-$(pwd)/extension}
DEBUG_PORT=${DEBUG_PORT:-9222}

# Create profile directory if it doesn't exist
mkdir -p "$PROFILE_DIR"

echo "🌐 Launching Chrome for AI Scraping..."
echo "Profile: $PROFILE_DIR"
echo "Extension: $EXTENSION_DIR"
echo "Debug Port: $DEBUG_PORT"

$CHROME_BIN \
  --remote-debugging-port=$DEBUG_PORT \
  --user-data-dir="$PROFILE_DIR" \
  --load-extension="$EXTENSION_DIR" \
  --disable-background-networking \
  --disable-default-apps \
  --disable-extensions-except="$EXTENSION_DIR" \
  --no-first-run \
  --no-default-browser-check \
  --disable-popup-blocking \
  --disable-translate \
  --disable-sync \
  --disable-web-security \
  --disable-site-isolation-trials \
  --disable-features=IsolateOrigins,site-per-process \
  --disable-blink-features=AutomationControlled \
  --disable-infobars \
  --disable-dev-shm-usage \
  --no-sandbox \
  --enable-automation \
  --enable-logging \
  --log-level=0 \
  --v=1 \
  "$@"
