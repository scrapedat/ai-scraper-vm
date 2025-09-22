#!/bin/bash
# AI Scraper VM Launch Script
# Starts the complete AI scraping system

echo "🤖 AI Scraper VM - System Launch"
echo "================================"
echo ""

# Check system requirements
echo "🔍 Checking system requirements..."

# Check if Chrome is installed
if ! command -v google-chrome &> /dev/null; then
    echo "❌ Google Chrome not found"
    exit 1
fi

# Check if Python is available
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 not found"
    exit 1
fi

# Check if Mosquitto is available
if ! command -v mosquitto &> /dev/null; then
    echo "❌ Mosquitto MQTT broker not found"
    exit 1
fi

echo "✅ System requirements met"

# Create necessary directories
mkdir -p data logs chrome-profile

# Set environment variables
export PYTHONPATH=$PWD
export CHROME_BIN=google-chrome
export MQTT_BROKER=localhost
export MQTT_PORT=1883

echo "🚀 Starting AI Scraper VM..."

# Start the orchestrator
python3 src/orchestrator.py