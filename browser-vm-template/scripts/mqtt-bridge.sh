#!/bin/bash
# MQTT Bridge for Browser VM
# Maintains connection to main orchestrator

echo "📡 Starting MQTT Bridge for Browser VM..."

# Wait for Chrome to start
sleep 5

# MQTT Bridge using Node.js client
node << 'EOF'
const mqtt = require('mqtt');
const os = require('os');

const VM_ID = process.env.AI_SCRAPER_VM_ID || `vm-browser-extension-${Date.now()}`;
const MQTT_BROKER = process.env.MQTT_BROKER_HOST || 'localhost';
const MQTT_PORT = process.env.MQTT_BROKER_PORT || 1883;

console.log(`🔌 Connecting to MQTT broker: ${MQTT_BROKER}:${MQTT_PORT}`);
console.log(`📡 VM Instance: ${VM_ID}`);

const client = mqtt.connect(`mqtt://${MQTT_BROKER}:${MQTT_PORT}`, {
    clientId: VM_ID,
    keepalive: 60,
    reconnectPeriod: 5000,
    connectTimeout: 30000
});

client.on('connect', () => {
    console.log('✅ MQTT Bridge connected');
    
    // Subscribe to VM-specific topics
    const topics = [
        `ai-scraper/${VM_ID}/commands`,
        `ai-scraper/broadcast/commands`,
        `ai-scraper/${VM_ID}/config`,
        'ai-scraper/vm-control'
    ];
    
    topics.forEach(topic => {
        client.subscribe(topic, (err) => {
            if (err) {
                console.error(`❌ Failed to subscribe to ${topic}:`, err);
            } else {
                console.log(`📡 Subscribed to: ${topic}`);
            }
        });
    });
    
    // Report VM status
    const statusReport = {
        vmId: VM_ID,
        hostname: os.hostname(),
        status: 'ready',
        timestamp: new Date().toISOString(),
        capabilities: ['chrome', 'extension', 'stealth'],
        resources: {
            memory: os.totalmem(),
            cpus: os.cpus().length
        }
    };
    
    client.publish('ai-scraper/vm-status', JSON.stringify(statusReport), { qos: 1 });
    console.log('📤 VM status reported');
});

client.on('message', (topic, message) => {
    try {
        const data = JSON.parse(message.toString());
        console.log(`📥 Received message on ${topic}:`, data);
        
        // Forward to Chrome extension via HTTP
        fetch('http://localhost:9222/json/extension', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                topic,
                data,
                timestamp: new Date().toISOString()
            })
        }).catch(err => {
            console.error('❌ Failed to forward message to extension:', err);
        });
        
    } catch (error) {
        console.error('❌ Failed to process message:', error);
    }
});

client.on('error', (error) => {
    console.error('❌ MQTT Bridge error:', error);
});

client.on('close', () => {
    console.log('🔌 MQTT Bridge disconnected');
});

// Reconnection handling
let reconnectAttempts = 0;
const maxReconnectAttempts = 10;

client.on('reconnect', () => {
    reconnectAttempts++;
    console.log(`🔄 Attempting to reconnect (${reconnectAttempts}/${maxReconnectAttempts})...`);
    
    if (reconnectAttempts >= maxReconnectAttempts) {
        console.error('❌ Maximum reconnection attempts reached. Exiting...');
        process.exit(1);
    }
});

// Cleanup handlers
const cleanup = () => {
    console.log('🛑 Shutting down MQTT Bridge...');
    
    // Report offline status
    client.publish('ai-scraper/vm-status', JSON.stringify({
        vmId: VM_ID,
        status: 'offline',
        timestamp: new Date().toISOString()
    }), { qos: 1 }, () => {
        client.end(true, () => {
            console.log('👋 MQTT Bridge shutdown complete');
            process.exit(0);
        });
    });
};

process.on('SIGINT', cleanup);
process.on('SIGTERM', cleanup);
process.on('uncaughtException', (error) => {
    console.error('❌ Uncaught exception:', error);
    cleanup();
});

console.log('🔄 MQTT Bridge running...');
EOF