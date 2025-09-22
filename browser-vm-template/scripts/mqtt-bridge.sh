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
        // The extension will listen for these commands
        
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

// Keep the bridge running
process.on('SIGINT', () => {
    console.log('🛑 Shutting down MQTT Bridge...');
    client.end();
    process.exit(0);
});

console.log('🔄 MQTT Bridge running...');
EOF