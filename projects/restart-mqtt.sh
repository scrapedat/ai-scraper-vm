#!/bin/bash

# Restart MQTT Broker with WebSocket support
echo "🔄 Restarting MQTT Broker with WebSocket support..."

# Stop current broker
pkill -f "node.*broker.js"
sleep 2

# Start new broker
cd ../mcp-mqtt-ollama/mqtt-broker || exit
nohup npm start > ../../logs/mqtt-broker.log 2>&1 &
echo "✅ MQTT Broker restarted (PID: $!)"