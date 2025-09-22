#!/usr/bin/env node

// FOXHOUND Express Server
// Main API server bridging frontend and backend services

const express = require('express');
const cors = require('cors');
const bodyParser = require('body-parser');
const mqtt = require('mqtt');

class FOXHOUNDServer {
    constructor() {
        this.app = express();
        this.mqttClient = null;
        this.port = process.env.PORT || 3001;
        this.mqttConnected = false;

        // Middleware
        this.app.use(cors());
        this.app.use(bodyParser.json());
        this.app.use(bodyParser.urlencoded({ extended: true }));

        // Routes
        this.setupRoutes();
    }

    async initialize() {
        // Connect to MQTT broker
        const mqttBroker = process.env.MQTT_BROKER || 'mqtt://foxhound-mqtt:1883';

        this.mqttClient = mqtt.connect(mqttBroker);

        return new Promise((resolve, reject) => {
            this.mqttClient.on('connect', () => {
                console.log('🔌 Connected to MQTT broker');
                this.mqttConnected = true;

                // Subscribe to relevant topics
                this.mqttClient.subscribe('auction/results');
                this.mqttClient.subscribe('mcp/browser/results');
                this.mqttClient.subscribe('scraper/results');

                resolve();
            });

            this.mqttClient.on('error', (error) => {
                console.error('❌ MQTT connection error:', error);
                this.mqttConnected = false;
                reject(error);
            });

            this.mqttClient.on('message', (topic, message) => {
                console.log('📨 MQTT message received:', topic, message.toString());
                // Handle incoming messages if needed
            });
        });
    }

    setupRoutes() {
        // Status endpoint
        this.app.get('/status', (req, res) => this.handleStatus(req, res));

        // Health check
        this.app.get('/health', (req, res) => this.handleHealth(req, res));

        // Command processing
        this.app.post('/command', (req, res) => this.handleCommand(req, res));

        // Authentication endpoints
        this.app.post('/auth/login', (req, res) => this.handleLogin(req, res));
        this.app.post('/auth/register', (req, res) => this.handleRegister(req, res));

        // Data management
        this.app.get('/data/export', (req, res) => this.handleDataExport(req, res));
        this.app.post('/data/import', (req, res) => this.handleDataImport(req, res));

        // AI Hub endpoints
        this.app.get('/ai/models', (req, res) => this.handleGetModels(req, res));
        this.app.post('/ai/update', (req, res) => this.handleUpdateModel(req, res));

        // OTACON endpoints
        this.app.post('/api/otacon/translate', (req, res) => this.handleOTACONTranslate(req, res));
        this.app.get('/api/otacon/dashboard/updates', (req, res) => this.handleOTACONUpdates(req, res));
        this.app.get('/api/otacon/tasks/:id', (req, res) => this.handleOTACONTaskStatus(req, res));

        // 404 handler
        this.app.use((req, res) => {
            res.status(404).json({ error: 'Endpoint not found' });
        });

        // Error handler
        this.app.use((error, req, res, next) => {
            console.error('Server error:', error);
            res.status(500).json({ error: 'Internal server error' });
        });
    }

    handleStatus(req, res) {
        res.json({
            status: 'online',
            mqttConnected: this.mqttConnected,
            timestamp: new Date().toISOString()
        });
    }

    async handleCommand(req, res) {
        try {
            const { command, args, source } = req.body;
            console.log('📨 HTTP Command received:', { command, args, source });

            const result = await this.processCommand(command, args);

            res.json({
                success: true,
                result: result,
                timestamp: new Date().toISOString()
            });
        } catch (error) {
            console.error('❌ Command processing error:', error);
            res.status(500).json({
                success: false,
                error: error.message,
                timestamp: new Date().toISOString()
            });
        }
    }

    handleHealth(req, res) {
        res.json({
            status: 'healthy',
            uptime: process.uptime(),
            mqttStatus: this.mqttConnected ? 'connected' : 'disconnected'
        });
    }

    // Authentication handlers
    async handleLogin(req, res) {
        try {
            const { username, password } = req.body;
            // Integrate with auth-manager.js
            const result = await this.authenticateUser(username, password);
            res.json({ success: true, ...result });
        } catch (error) {
            res.status(401).json({ success: false, error: error.message });
        }
    }

    async handleRegister(req, res) {
        try {
            const { username, password, email } = req.body;
            // Integrate with auth-manager.js
            const result = await this.registerUser(username, password, email);
            res.json({ success: true, ...result });
        } catch (error) {
            res.status(400).json({ success: false, error: error.message });
        }
    }

    // Data management handlers
    handleDataExport(req, res) {
        // Export user data, preferences, etc.
        res.json({ message: 'Data export functionality' });
    }

    handleDataImport(req, res) {
        // Import data
        res.json({ message: 'Data import functionality' });
    }

    // AI Hub handlers
    handleGetModels(req, res) {
        res.json({
            models: ['claude-3', 'gpt-4', 'local-llama'],
            current: 'claude-3'
        });
    }

    handleUpdateModel(req, res) {
        const { model } = req.body;
        // Update model configuration
        res.json({ success: true, message: `Switched to ${model}` });
    }

    // OTACON handlers
    async handleOTACONTranslate(req, res) {
        try {
            const { message, context } = req.body;

            // Import OTACON translator dynamically
            const { OTACON } = require('./otacon-translator');

            // Create OTACON instance if not exists
            if (!this.otaconInstance) {
                this.otaconInstance = new OTACON();
            }

            // Translate the message
            const task = await this.otaconInstance.translateToTask(message, context);

            res.json(task);
        } catch (error) {
            console.error('OTACON translation error:', error);
            res.status(500).json({ error: error.message });
        }
    }

    async handleOTACONUpdates(req, res) {
        try {
            // Import OTACON translator dynamically
            const { OTACON } = require('./otacon-translator');

            // Create OTACON instance if not exists
            if (!this.otaconInstance) {
                this.otaconInstance = new OTACON();
            }

            // Get morning updates
            const updates = await this.otaconInstance.getMorningUpdates();

            res.json(updates);
        } catch (error) {
            console.error('OTACON updates error:', error);
            res.status(500).json({ error: error.message });
        }
    }

    async handleOTACONTaskStatus(req, res) {
        try {
            const taskId = parseInt(req.params.id);

            // Import OTACON translator dynamically
            const { OTACON } = require('./otacon-translator');

            // Create OTACON instance if not exists
            if (!this.otaconInstance) {
                this.otaconInstance = new OTACON();
            }

            // Get task status
            const task = this.otaconInstance.tasks.get(taskId);

            if (!task) {
                return res.status(404).json({ error: 'Task not found' });
            }

            res.json(task);
        } catch (error) {
            console.error('OTACON task status error:', error);
            res.status(500).json({ error: error.message });
        }
    }

    async connectMQTT() {
        console.log('🔌 Connecting to MQTT broker...');

        this.mqttClient = mqtt.connect('mqtt://localhost:1883');

        return new Promise((resolve, reject) => {
            this.mqttClient.on('connect', () => {
                console.log('✅ HTTP Bridge connected to MQTT');
                this.mqttConnected = true;

                // Subscribe to response topics
                this.mqttClient.subscribe('auction/result');
                this.mqttClient.subscribe('mcp/browser/response');
                this.mqttClient.subscribe('foxhound/results');

                resolve();
            });

            this.mqttClient.on('error', (error) => {
                console.error('❌ MQTT connection error:', error);
                this.mqttConnected = false;
                reject(error);
            });

            this.mqttClient.on('message', (topic, message) => {
                this.handleMQTTMessage(topic, message);
            });

            // Timeout after 10 seconds
            setTimeout(() => {
                reject(new Error('MQTT connection timeout'));
            }, 10000);
        });
    }

    async processCommand(command, args) {
        console.log('🎯 Processing command:', command, args);

        switch (command) {
            case 'search_auctions':
                return await this.handleAuctionSearch(args);

            case 'search_content':
                return await this.handleContentSearch(args);

            case 'get_status':
                return await this.handleGetStatus(args);

            case 'browse_url':
                return await this.handleBrowseUrl(args);

            case 'extract_data':
                return await this.handleExtractData(args);

            default:
                throw new Error(`Unknown command: ${command}`);
        }
    }

    async handleAuctionSearch(args) {
        const { location, endBefore } = args;

        const message = {
            id: `http-${Date.now()}`,
            location: location,
            endBefore: endBefore || new Date(Date.now() + 7 * 24 * 60 * 60 * 1000).toISOString(),
            description: `Search auctions in ${location}`,
            requestedBy: 'FOXHOUND-HTTP'
        };

        console.log('🏛️ Sending auction search:', message);

        this.mqttClient.publish('auction/search', JSON.stringify(message));

        // Return immediate response
        return {
            status: 'search_initiated',
            location: location,
            messageId: message.id
        };
    }

    async handleContentSearch(args) {
        const { searchTerm } = args;

        const message = {
            id: `http-${Date.now()}`,
            searchTerm: searchTerm,
            description: `Search for: ${searchTerm}`,
            requestedBy: 'FOXHOUND-HTTP'
        };

        console.log('🔍 Sending content search:', message);

        // For now, we'll simulate a content search
        // In a full implementation, this would connect to web scraping services
        return {
            status: 'search_simulated',
            searchTerm: searchTerm,
            messageId: message.id,
            note: 'Content search simulation - connect to web scraping service for real results'
        };
    }

    async handleGetStatus(args) {
        return {
            status: 'online',
            mqttConnected: this.mqttConnected,
            timestamp: new Date().toISOString(),
            services: {
                httpBridge: 'running',
                mqttBroker: this.mqttConnected ? 'connected' : 'disconnected',
                auctionService: 'available',
                webScraping: 'simulated'
            }
        };
    }

    async handleBrowseUrl(args) {
        const { url } = args;

        const message = {
            id: `http-${Date.now()}`,
            tool: 'navigate_to_url',
            args: {
                url: url,
                description: `Navigate to ${url}`
            }
        };

        console.log('🌐 Sending browse request:', message);

        this.mqttClient.publish('mcp/browser/execute', JSON.stringify(message));

        return {
            status: 'browse_initiated',
            url: url,
            messageId: message.id
        };
    }

    async handleExtractData(args) {
        const { url, description } = args;

        const message = {
            id: `http-${Date.now()}`,
            tool: 'extract_data',
            args: {
                description: description || 'Extract relevant data',
                url: url
            }
        };

        console.log('📊 Sending extract request:', message);

        this.mqttClient.publish('mcp/browser/execute', JSON.stringify(message));

        return {
            status: 'extraction_initiated',
            url: url,
            messageId: message.id
        };
    }

    handleMQTTMessage(topic, message) {
        try {
            const data = JSON.parse(message.toString());
            console.log('📨 MQTT Message received:', topic, data);

            // Publish results to frontend topics for real-time updates
            if (topic === 'auction/result') {
                this.mqttClient.publish('foxhound/auction/results', JSON.stringify(data));
            } else if (topic === 'mcp/browser/response') {
                this.mqttClient.publish('foxhound/scraping/results', JSON.stringify(data));
            } else if (topic.includes('foxhound/results')) {
                // Already a foxhound result, ensure it's published to frontend
                this.mqttClient.publish('foxhound/dashboard/updates', JSON.stringify({
                    type: 'result',
                    data: data,
                    timestamp: new Date().toISOString()
                }));
            }

            // Publish general status updates
            this.mqttClient.publish('foxhound/status/updates', JSON.stringify({
                type: 'mqtt_message',
                topic: topic,
                timestamp: new Date().toISOString()
            }));

        } catch (error) {
            console.error('❌ Error parsing MQTT message:', error);
        }
    }

    // Authentication methods (integrate with auth-manager.js)
    async authenticateUser(username, password) {
        // Placeholder - integrate with AuthManager
        if (username === 'snake' && password === 'foxhound2024') {
            return {
                sessionId: 'session-' + Date.now(),
                username: username,
                expires: new Date(Date.now() + 24 * 60 * 60 * 1000).toISOString()
            };
        }
        throw new Error('Invalid credentials');
    }

    async registerUser(username, password, email) {
        // Placeholder - integrate with AuthManager
        return {
            username: username,
            email: email,
            created: new Date().toISOString()
        };
    }

    async start() {
        await this.initialize();

        return new Promise((resolve, reject) => {
            this.app.listen(this.port, (err) => {
                if (err) {
                    console.error('❌ Failed to start FOXHOUND server:', err);
                    reject(err);
                } else {
                    console.log(`🚀 FOXHOUND Server running at http://localhost:${this.port}`);
                    console.log('🔌 MQTT Status:', this.mqttConnected ? 'Connected' : 'Disconnected');
                    console.log('📡 Ready to handle FOXHOUND commands');
                    resolve();
                }
            });
        });
    }

    stop() {
        if (this.mqttClient) {
            this.mqttClient.end();
        }
        console.log('🔌 FOXHOUND Server stopped');
    }
}

// Start the FOXHOUND Server
if (require.main === module) {
    const server = new FOXHOUNDServer();

    // Handle graceful shutdown
    process.on('SIGINT', () => {
        console.log('\n🛑 Shutting down FOXHOUND Server...');
        server.stop();
        process.exit(0);
    });

    process.on('SIGTERM', () => {
        console.log('\n🛑 Shutting down FOXHOUND Server...');
        server.stop();
        process.exit(0);
    });

    server.start().catch(console.error);
}

module.exports = FOXHOUNDServer;