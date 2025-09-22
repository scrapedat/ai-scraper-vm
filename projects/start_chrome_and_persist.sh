#!/bin/bash

start_and_monitor_chrome() {
    echo "$(date): Starting chrome..."
    
    # Run start_chrome.sh and capture its output with timestamps
    /opt/lindy/start_chrome.sh 2>&1 | while IFS= read -r line; do
        echo "$(date): [start_chrome.sh] $line"
    done &
    
    # Wait for chrome to actually start
    while ! pgrep -x "chrome" > /dev/null; do
        sleep 0.1
    done
    
    # Get the actual chrome PID (might be different due to exec)
    chrome_pid=$(pgrep -x "chrome" | head -1)
    echo "$(date): Chrome started with PID: $chrome_pid"
    
    # Wait for chrome to exit
    tail --pid="$chrome_pid" -f /dev/null
    
    echo "$(date): Chrome process ended, restarting..."
}

# Continuous monitoring loop
while true; do
    start_and_monitor_chrome
done