#!/bin/bash

# Enhanced FOXHOUND Launch Script
# Starts the complete system with MQTT WebSocket support for advanced features

echo "🚀 FOXHOUND Enhanced Mission Control - Full System Launch"
echo "======================================================="
echo ""

# Check if we're in the right directory
if [ ! -d "../mcp-mqtt-ollama" ]; then
    echo "❌ Error: mcp-mqtt-ollama directory not found"
    echo "Please ensure the mcp-mqtt-ollama directory exists in the parent directory"
    exit 1
fi

# Function to check if a port is in use
check_port() {
    if lsof -Pi :"$1" -sTCP:LISTEN -t >/dev/null 2>&1 ; then
        echo "❌ Port $1 is already in use"
        return 1
    else
        echo "✅ Port $1 is available"
        return 0
    fi
}

# Check required ports
echo "🔍 Checking system requirements..."
if check_port 1883; then
    MQTT_RUNNING=false
else
    echo "⚠️ MQTT port 1883 in use - assuming existing broker is running"
    MQTT_RUNNING=true
fi
check_port 8265 || echo "⚠️ Warning: MCP port 8265 may conflict"
check_port 8001 || echo "⚠️ Warning: Dashboard port 8001 may conflict"

echo ""
echo "🎯 Starting Enhanced FOXHOUND System Components..."
echo ""

# Start MQTT Broker with WebSocket support
if [ "$MQTT_RUNNING" = false ]; then
    echo "1️⃣ Starting MQTT Broker with WebSocket support..."
    cd ../mcp-mqtt-ollama/mqtt-broker || exit
    nohup npm start > ../../logs/mqtt-broker.log 2>&1 &
    MQTT_PID=$!
    echo "   MQTT Broker started (PID: $MQTT_PID) - WebSocket on port 9001"
    cd ../../foxhound || exit
    sleep 3
else
    echo "1️⃣ Using existing MQTT Broker with WebSocket support..."
    MQTT_PID="existing"
fi

# Start MCP Server
echo "2️⃣ Starting MCP Server..."
cd ../mcp-mqtt-ollama/mcp-server || exit
npm install > /dev/null 2>&1
nohup node server-simple.js > ../../logs/mcp-server.log 2>&1 &
MCP_PID=$!
echo "   MCP Server started (PID: $MCP_PID)"
cd ../../foxhound || exit
sleep 2

# Start Browser Automation with enhanced features
echo "3️⃣ Starting Enhanced Browser Automation..."
cd ../mcp-mqtt-ollama/browser-automation-mcp || exit
npm install > /dev/null 2>&1
nohup node mqtt-date-auction-search.js > ../../logs/browser-automation.log 2>&1 &
BROWSER_PID=$!
echo "   Browser Automation started (PID: $BROWSER_PID)"
cd ../../foxhound || exit
sleep 2

# Start Enhanced FOXHOUND Dashboard
echo "4️⃣ Starting Enhanced FOXHOUND Dashboard..."
nohup python3 -m http.server 8001 > ../logs/foxhound-dashboard.log 2>&1 &
DASHBOARD_PID=$!
echo "   FOXHOUND Dashboard started (PID: $DASHBOARD_PID)"

echo ""
echo "🎉 Enhanced FOXHOUND System Launch Complete!"
echo "============================================="
echo ""
echo "🌐 FOXHOUND Dashboard: http://localhost:8001"
echo ""
echo "📊 Enhanced System Status:"
echo "   • MQTT Broker:     localhost:1883 + WebSocket:9001 (PID: $MQTT_PID)"
echo "   • MCP Server:      localhost:8265 (PID: $MCP_PID)"
echo "   • Browser Auto:    Running (PID: $BROWSER_PID)"
echo "   • FOXHOUND UI:     localhost:8001 (PID: $DASHBOARD_PID)"
echo ""
echo "🎮 Advanced Mission Commands:"
echo "   • advanced space search    - Multi-site space intelligence"
echo "   • monitor [url]           - Real-time page monitoring"
echo "   • intelligent scrape [url] - AI-powered scraping"
echo "   • coordinate [urls]       - Multi-site coordination"
echo "   • discover selectors [url] - AI selector discovery"
echo ""
echo "🔧 Enhanced Features:"
echo "   • Real-time DOM monitoring"
echo "   • Dynamic content detection"
echo "   • Anti-bot measure handling"
echo "   • Multi-instance coordination"
echo "   • Live page change alerts"
echo ""
echo "🐍 Stay frosty, Snake. Enhanced FOXHOUND is ready for advanced missions!"
echo ""
echo "💡 To stop the system: kill $MQTT_PID $MCP_PID $BROWSER_PID $DASHBOARD_PID"
echo ""

# Save PIDs for easy shutdown
if [ "$MQTT_PID" != "existing" ]; then
    echo "$MQTT_PID $MCP_PID $BROWSER_PID $DASHBOARD_PID" > foxhound-pids.txt
else
    echo "$MCP_PID $BROWSER_PID $DASHBOARD_PID" > foxhound-pids.txt
fi

# Keep the script running to show logs
echo "📋 System logs are being written to ../logs/ directory"
echo "Press Ctrl+C to stop monitoring (system will continue running)"
echo ""

# Monitor logs
tail -f ../logs/*.log