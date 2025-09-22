#!/bin/bash
# Enhanced Chrome launcher for Browser VM with stealth capabilities

echo "🌐 Launching AI Scraper Browser VM..."

# Generate unique VM instance ID
VM_ID="${VM_INSTANCE_PREFIX}-$(date +%s)-$(hostname)"
echo "VM Instance ID: $VM_ID"

# Chrome flags optimized for AI scraping with stealth
CHROME_FLAGS=(
    # Remote debugging
    --remote-debugging-port=9222
    --remote-debugging-address=0.0.0.0
    
    # User data and extensions
    --user-data-dir="$CHROME_PROFILE_DIR"
    --load-extension="$EXTENSION_DIR"
    --disable-extensions-except="$EXTENSION_DIR"
    
    # Stealth and automation
    --no-first-run
    --no-default-browser-check
    --disable-background-networking
    --disable-default-apps
    --disable-popup-blocking
    --disable-translate
    --disable-sync
    --disable-web-security
    --disable-site-isolation-trials
    --disable-features=IsolateOrigins,site-per-process
    --disable-blink-features=AutomationControlled
    --disable-infobars
    --disable-dev-shm-usage
    --no-sandbox
    --enable-automation
    
    # Performance and stability
    --disable-gpu
    --disable-software-rasterizer
    --disable-background-timer-throttling
    --disable-backgrounding-occluded-windows
    --disable-renderer-backgrounding
    --disable-field-trial-config
    --disable-ipc-flooding-protection
    
    # Window settings
    --window-size=1920,1080
    --window-position=0,0
    --force-device-scale-factor=1.0
    
    # Memory and process
    --max_old_space_size=4096
    --memory-pressure-off
    --max-unused-resource-memory-usage-percentage=5
    
    # Logging
    --enable-logging
    --log-level=0
    --v=1
)

# Set additional environment variables
export CHROME_USER_DATA_DIR="$CHROME_PROFILE_DIR"
export CHROME_EXTENSION_DIR="$EXTENSION_DIR"
export AI_SCRAPER_VM_ID="$VM_ID"

# Create profile directory
mkdir -p "$CHROME_PROFILE_DIR"

# Wait for X server
sleep 2

echo "🚀 Starting Chrome with stealth capabilities..."
exec "$CHROME_BIN" "${CHROME_FLAGS[@]}"