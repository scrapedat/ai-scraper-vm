// AI Scraper Extension - Background Service Worker
// Manages MQTT connection and coordinates between content scripts

class AIScraperBackground {
    constructor() {
        this.mqttClient = null;
        this.connected = false;
        this.brokerUrl = 'ws://localhost:9001/mqtt';
        this.vmInstanceId = null;
        this.activeOperations = new Map();
        
        // Initialize on startup
        this.initialize();
    }
    
    async initialize() {
        console.log('🤖 AI Scraper Extension - Background Service Starting...');
        
        // Get VM instance ID from storage or generate new one
        const result = await chrome.storage.local.get(['vmInstanceId']);
        this.vmInstanceId = result.vmInstanceId || this.generateVMInstanceId();
        await chrome.storage.local.set({ vmInstanceId: this.vmInstanceId });
        
        // Setup event listeners
        this.setupEventListeners();
        
        // Connect to MQTT broker
        await this.connectToMQTT();
        
        console.log(`✅ AI Scraper Extension initialized - VM: ${this.vmInstanceId}`);
    }
    
    generateVMInstanceId() {
        const timestamp = Date.now();
        const random = Math.random().toString(36).substring(7);
        return `vm-browser-extension-${timestamp}-${random}`;
    }
    
    setupEventListeners() {
        // Handle tab updates
        chrome.tabs.onUpdated.addListener((tabId, changeInfo, tab) => {
            if (changeInfo.status === 'complete' && tab.url) {
                this.reportTabActivity(tabId, 'page_loaded', { url: tab.url });
            }
        });
        
        // Handle messages from content scripts
        chrome.runtime.onMessage.addListener((message, sender, sendResponse) => {
            this.handleContentScriptMessage(message, sender, sendResponse);
            return true; // Keep channel open for async response
        });
        
        // Handle extension lifecycle
        chrome.runtime.onSuspend.addListener(() => {
            this.cleanup();
        });
    }
    
    async connectToMQTT() {
        try {
            // Import MQTT library (assuming we have it available)
            // In a real implementation, we'd bundle mqtt.js
            
            console.log('🔌 Connecting to MQTT broker...');
            
            // Simulate MQTT connection for now
            // In production, use actual MQTT WebSocket connection
            this.connected = true;
            
            // Subscribe to AI command topics
            this.subscribeToAICommands();
            
            // Report initial status
            this.reportStatus('connected', {
                vmInstanceId: this.vmInstanceId,
                timestamp: Date.now()
            });
            
        } catch (error) {
            console.error('❌ Failed to connect to MQTT:', error);
            this.connected = false;
        }
    }
    
    subscribeToAICommands() {
        // Subscribe to topics specific to this VM instance
        const topics = [
            `ai-scraper/${this.vmInstanceId}/commands`,
            `ai-scraper/broadcast/commands`,
            `ai-scraper/${this.vmInstanceId}/config`
        ];

        console.log('📡 Subscribed to command topics:', topics);

        // In production, set up actual MQTT message handlers
        // For now, simulate message handling
        this.setupMQTTMessageHandlers();
    }

    setupMQTTMessageHandlers() {
        // Simulate MQTT message handling (in production, this would be done by the MQTT library)
        console.log('🔧 Setting up MQTT message handlers...');

        // In a real implementation, the MQTT library would call these handlers
        // For simulation, we'll assume messages come through a different mechanism
    }

    // Handle AI commands received via MQTT
    async handleAICommand(message) {
        try {
            console.log('🎯 Received AI command:', message);

            const { command, params, operationId, targetTab } = message;

            // Validate command
            if (!command || !operationId) {
                console.error('Invalid AI command - missing required fields');
                return;
            }

            // Execute the command
            await this.executeAICommand({
                operationId,
                action: command,
                params: params || {},
                targetTab: targetTab || null
            });

        } catch (error) {
            console.error('Failed to handle AI command:', error);
            await this.reportError(null, error);
        }
    }
    
    async handleContentScriptMessage(message, sender, sendResponse) {
        try {
            switch (message.action) {
                case 'dom_structure':
                    await this.reportDOMStructure(sender.tab.id, message.data);
                    sendResponse({ success: true });
                    break;
                    
                case 'extraction_complete':
                    await this.reportExtractionResults(message.operationId, message.data);
                    sendResponse({ success: true });
                    break;
                    
                case 'page_interaction':
                    await this.reportPageInteraction(sender.tab.id, message.data);
                    sendResponse({ success: true });
                    break;
                    
                case 'error_report':
                    await this.reportError(sender.tab.id, message.error);
                    sendResponse({ success: true });
                    break;
                    
                default:
                    console.warn('Unknown message action:', message.action);
                    sendResponse({ success: false, error: 'Unknown action' });
            }
        } catch (error) {
            console.error('Error handling content script message:', error);
            sendResponse({ success: false, error: error.message });
        }
    }
    
    async reportDOMStructure(tabId, structure) {
        const report = {
            vmInstanceId: this.vmInstanceId,
            tabId: tabId,
            timestamp: Date.now(),
            action: 'dom_structure',
            data: structure
        };
        
        await this.publishToMQTT('ai-scraper/dom-structure', report);
    }
    
    async reportExtractionResults(operationId, results) {
        const report = {
            vmInstanceId: this.vmInstanceId,
            operationId: operationId,
            timestamp: Date.now(),
            action: 'extraction_complete',
            data: results
        };
        
        await this.publishToMQTT('ai-scraper/extraction-results', report);
    }
    
    async reportPageInteraction(tabId, interaction) {
        const report = {
            vmInstanceId: this.vmInstanceId,
            tabId: tabId,
            timestamp: Date.now(),
            action: 'page_interaction',
            data: interaction
        };
        
        await this.publishToMQTT('ai-scraper/page-interactions', report);
    }
    
    async reportTabActivity(tabId, activity, details) {
        const report = {
            vmInstanceId: this.vmInstanceId,
            tabId: tabId,
            timestamp: Date.now(),
            activity: activity,
            details: details
        };
        
        await this.publishToMQTT('ai-scraper/tab-activity', report);
    }
    
    async reportStatus(status, details = {}) {
        const statusReport = {
            vmInstanceId: this.vmInstanceId,
            status: status,
            timestamp: Date.now(),
            details: details
        };
        
        await this.publishToMQTT('ai-scraper/vm-status', statusReport);
    }
    
    async reportError(tabId, error) {
        const errorReport = {
            vmInstanceId: this.vmInstanceId,
            tabId: tabId,
            timestamp: Date.now(),
            error: {
                message: error.message,
                stack: error.stack,
                url: error.url
            }
        };
        
        await this.publishToMQTT('ai-scraper/errors', errorReport);
    }
    
    async publishToMQTT(topic, message) {
        if (!this.connected) {
            console.warn('MQTT not connected, queuing message:', topic);
            return;
        }
        
        try {
            // In production, use actual MQTT publish
            console.log(`📤 Publishing to ${topic}:`, message);
            
            // Simulate publishing for now
            // this.mqttClient.publish(topic, JSON.stringify(message));
            
        } catch (error) {
            console.error('Failed to publish MQTT message:', error);
        }
    }
    
    // Execute AI commands received via MQTT
    async executeAICommand(command) {
        try {
            const { operationId, action, params, targetTab } = command;
            
            // Store operation for tracking
            this.activeOperations.set(operationId, {
                command,
                startTime: Date.now(),
                status: 'executing'
            });
            
            // Send command to appropriate content script
            const response = await chrome.tabs.sendMessage(targetTab, {
                action: 'execute_ai_command',
                operationId: operationId,
                command: action,
                params: params
            });
            
            // Update operation status
            this.activeOperations.set(operationId, {
                ...this.activeOperations.get(operationId),
                status: 'completed',
                response: response,
                endTime: Date.now()
            });
            
            // Report completion
            await this.reportExtractionResults(operationId, response);
            
        } catch (error) {
            console.error('Failed to execute AI command:', error);
            await this.reportError(null, error);
        }
    }
    
    cleanup() {
        console.log('🧹 Cleaning up AI Scraper Extension...');
        if (this.mqttClient) {
            // Disconnect MQTT
            this.connected = false;
        }
        
        // Report shutdown
        this.reportStatus('disconnecting');
    }
}

// Initialize the background service
const aiScraperBackground = new AIScraperBackground();