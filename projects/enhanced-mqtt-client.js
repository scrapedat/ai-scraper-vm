// Enhanced MQTT Client for Advanced Web Scraping
// Leverages MQTT's real-time capabilities for complex scraping operations

class EnhancedMQTTClient {
    constructor() {
        this.client = null;
        this.connected = false;
        this.brokerUrl = 'ws://localhost:9001/mqtt'; // WebSocket MQTT
        this.topics = {
            // Core scraping operations
            scrape_request: 'mcp/browser/execute',
            scrape_response: 'mcp/browser/response',
            scrape_status: 'mcp/browser/status',

            // Advanced features
            dom_changes: 'mcp/browser/dom_changes',
            page_events: 'mcp/browser/page_events',
            network_requests: 'mcp/browser/network',
            console_logs: 'mcp/browser/console',

            // Multi-instance coordination
            instance_status: 'mcp/browser/instances',
            load_balancing: 'mcp/browser/load_balance',

            // Real-time monitoring
            site_monitoring: 'mcp/browser/monitor',
            alert_system: 'mcp/browser/alerts'
        };

        this.activeOperations = new Map();
        this.pageMonitors = new Map();
        this.eventSubscriptions = new Set();
    }

    async initialize() {
        console.log('🚀 Initializing Enhanced MQTT Client...');
        await this.connect();
        this.setupAdvancedFeatures();
        return this.connected;
    }

    async connect() {
        return new Promise((resolve, reject) => {
            try {
                // Use MQTT.js for WebSocket connection
                this.client = mqtt.connect(this.brokerUrl, {
                    reconnectPeriod: 5000,
                    connectTimeout: 10000,
                    keepalive: 60
                });

                this.client.on('connect', () => {
                    console.log('✅ Enhanced MQTT connected');
                    this.connected = true;
                    this.subscribeToTopics();
                    this.updateStatusIndicators('connected');
                    resolve(true);
                });

                this.client.on('error', (error) => {
                    console.error('❌ MQTT connection error:', error);
                    this.connected = false;
                    this.updateStatusIndicators('disconnected');
                    reject(error);
                });

                this.client.on('message', (topic, message) => {
                    this.handleAdvancedMessage(topic, message);
                });

            } catch (error) {
                console.error('❌ Failed to initialize MQTT client:', error);
                reject(error);
            }
        });
    }

    subscribeToTopics() {
        const allTopics = Object.values(this.topics);

        allTopics.forEach(topic => {
            this.client.subscribe(topic, (err) => {
                if (err) {
                    console.error(`❌ Failed to subscribe to ${topic}:`, err);
                } else {
                    console.log(`📡 Subscribed to: ${topic}`);
                }
            });
        });
    }

    // Advanced Web Scraping Operations
    async intelligentScrape(url, options = {}) {
        const operationId = `scrape_${Date.now()}`;

        const scrapeRequest = {
            id: operationId,
            url: url,
            options: {
                waitForNetworkIdle: true,
                captureScreenshots: true,
                extractDynamicContent: true,
                handleAntiBot: true,
                ...options
            },
            timestamp: new Date().toISOString()
        };

        this.activeOperations.set(operationId, {
            type: 'scrape',
            request: scrapeRequest,
            status: 'pending'
        });

        console.log('🎯 Starting intelligent scrape:', operationId);
        this.client.publish(this.topics.scrape_request, JSON.stringify(scrapeRequest));

        return operationId;
    }

    // Real-time DOM Monitoring
    async monitorPage(url, selectors = [], options = {}) {
        const monitorId = `monitor_${Date.now()}`;

        const monitorRequest = {
            id: monitorId,
            url: url,
            selectors: selectors,
            options: {
                pollInterval: 5000,
                detectChanges: true,
                captureScreenshots: false,
                alertOnChanges: true,
                ...options
            },
            timestamp: new Date().toISOString()
        };

        this.pageMonitors.set(monitorId, monitorRequest);

        console.log('👁️ Starting page monitor:', monitorId);
        this.client.publish(this.topics.site_monitoring, JSON.stringify(monitorRequest));

        return monitorId;
    }

    // Dynamic Selector Discovery
    async discoverSelectors(url, contentType = 'auto') {
        const discoveryRequest = {
            id: `discovery_${Date.now()}`,
            url: url,
            contentType: contentType, // 'auto', 'ecommerce', 'news', 'social'
            timestamp: new Date().toISOString()
        };

        console.log('🔍 Starting selector discovery for:', contentType);
        this.client.publish(this.topics.scrape_request, JSON.stringify({
            ...discoveryRequest,
            tool: 'discover_selectors'
        }));

        return discoveryRequest.id;
    }

    // Multi-Site Coordination
    async coordinateScraping(urls, strategy = 'parallel') {
        const coordinationRequest = {
            id: `coord_${Date.now()}`,
            urls: urls,
            strategy: strategy, // 'parallel', 'sequential', 'distributed'
            timestamp: new Date().toISOString()
        };

        console.log(`🎭 Coordinating ${urls.length} sites with ${strategy} strategy`);
        this.client.publish('mcp/browser/coordinate', JSON.stringify(coordinationRequest));

        return coordinationRequest.id;
    }

    // Handle Advanced MQTT Messages
    handleAdvancedMessage(topic, message) {
        try {
            const data = JSON.parse(message.toString());
            console.log(`📨 Advanced MQTT: ${topic}`, data);

            switch (topic) {
                case this.topics.scrape_response:
                    this.handleScrapeResponse(data);
                    break;

                case this.topics.dom_changes:
                    this.handleDOMChanges(data);
                    break;

                case this.topics.page_events:
                    this.handlePageEvents(data);
                    break;

                case this.topics.site_monitoring:
                    this.handleMonitoringUpdate(data);
                    break;

                case this.topics.alert_system:
                    this.handleAlerts(data);
                    break;

                default:
                    console.log(`Unhandled advanced topic: ${topic}`);
            }
        } catch (error) {
            console.error('❌ Error parsing advanced MQTT message:', error);
        }
    }

    handleScrapeResponse(data) {
        const operation = this.activeOperations.get(data.id);
        if (operation) {
            operation.status = 'completed';
            operation.response = data;

            // Update FOXHOUND UI
            if (data.result) {
                window.foxhound.displayResults(data.result);
            }

            window.otacon.addMessage('FOXHOUND',
                `Intelligent scrape completed: ${data.result?.extractedItems || 0} items found`);

            console.log('✅ Scrape operation completed:', data.id);
        }
    }

    handleDOMChanges(data) {
        console.log('🔄 DOM Changes detected:', data.changes);

        // Update real-time monitoring display
        if (window.foxhound && data.changes) {
            window.foxhound.displayResults({
                type: 'dom_changes',
                changes: data.changes,
                timestamp: data.timestamp,
                url: data.url
            });
        }
    }

    handlePageEvents(data) {
        console.log('📱 Page Events:', data.events);

        // Handle real-time page interactions
        data.events.forEach(event => {
            if (event.type === 'click' || event.type === 'navigation') {
                window.otacon.addMessage('System', `Page event: ${event.type} on ${event.selector}`);
            }
        });
    }

    handleMonitoringUpdate(data) {
        const monitor = this.pageMonitors.get(data.monitorId);
        if (monitor) {
            console.log('📊 Monitoring update:', data);

            if (data.alerts && data.alerts.length > 0) {
                data.alerts.forEach(alert => {
                    window.otacon.addMessage('🚨 ALERT',
                        `Page change detected: ${alert.description}`);
                });
            }
        }
    }

    handleAlerts(data) {
        console.log('🚨 System Alert:', data);

        // Handle different alert types
        switch (data.alertType) {
            case 'anti_bot_detected':
                window.otacon.addMessage('⚠️ WARNING',
                    'Anti-bot measures detected. Switching strategies...');
                break;

            case 'rate_limit':
                window.otacon.addMessage('⏱️ RATE LIMIT',
                    'Rate limit detected. Implementing delays...');
                break;

            case 'content_changed':
                window.otacon.addMessage('🔄 CONTENT UPDATE',
                    `Content changed on monitored page: ${data.url}`);
                break;
        }
    }

    // Advanced Command Methods
    async startAdvancedSpaceSearch() {
        const spaceUrls = [
            'https://www.nasa.gov/news',
            'https://www.space.com/news',
            'https://www.sciencenews.org/topic/space',
            'https://www.3iatlas.com/research'
        ];

        console.log('🚀 Starting advanced space search across multiple sites');

        // Coordinate multi-site scraping
        const coordinationId = await this.coordinateScraping(spaceUrls, 'parallel');

        // Start monitoring for real-time updates
        spaceUrls.forEach(url => {
            this.monitorPage(url, [
                '.news-item',
                '.article-title',
                '.research-update',
                '.mission-announcement'
            ]);
        });

        return coordinationId;
    }

    updateStatusIndicators(status) {
        const mqttStatus = document.getElementById('mqtt-status');
        const aiStatus = document.getElementById('ai-status');

        if (mqttStatus) {
            const statusText = mqttStatus.querySelector('.status-text');
            const indicator = mqttStatus;

            indicator.classList.remove('connected', 'disconnected', 'active');

            switch (status) {
                case 'connected':
                    indicator.classList.add('connected');
                    statusText.textContent = 'MQTT Connected';
                    break;
                case 'disconnected':
                    indicator.classList.add('disconnected');
                    statusText.textContent = 'MQTT Disconnected';
                    break;
                case 'active':
                    indicator.classList.add('active');
                    statusText.textContent = 'MQTT Active';
                    break;
                default:
                    statusText.textContent = 'MQTT Connecting...';
            }
        }

        if (aiStatus) {
            const aiStatusText = aiStatus.querySelector('.status-text');
            aiStatus.classList.remove('connected', 'disconnected', 'active');

            if (status === 'connected') {
                aiStatus.classList.add('connected');
                aiStatusText.textContent = 'AI Ready';
            } else {
                aiStatus.classList.add('disconnected');
                aiStatusText.textContent = 'AI Standby';
            }
        }
    }

    disconnect() {
        if (this.client) {
            this.client.end();
            this.connected = false;
            this.updateStatusIndicators('disconnected');
        }
    }
}

// Enhanced command processing for FOXHOUND
class EnhancedCommandProcessor {
    constructor(mqttClient) {
        this.mqttClient = mqttClient;
        this.commandHistory = [];
    }

    async processCommand(command) {
        const cmd = command.toLowerCase().trim();
        this.commandHistory.push({ command, timestamp: new Date() });

        // Advanced space search
        if (cmd.includes('space') && (cmd.includes('search') || cmd.includes('news'))) {
            return await this.handleSpaceSearch(command);
        }

        // Real-time monitoring
        if (cmd.includes('monitor') || cmd.includes('watch')) {
            return await this.handleMonitoring(command);
        }

        // Multi-site coordination
        if (cmd.includes('multi') || cmd.includes('coordinat')) {
            return await this.handleMultiSite(command);
        }

        // Intelligent scraping
        if (cmd.includes('intelligent') || cmd.includes('smart')) {
            return await this.handleIntelligentScrape(command);
        }

        // Fallback to basic commands
        return this.fallbackToBasic(command);
    }

    async handleSpaceSearch(command) {
        window.otacon.addMessage('FOXHOUND',
            'Initiating advanced space intelligence gathering...');

        const operationId = await this.mqttClient.startAdvancedSpaceSearch();

        window.otacon.addMessage('FOXHOUND',
            `Advanced space search started (ID: ${operationId})`);
        window.otacon.addMessage('FOXHOUND',
            'Monitoring NASA, Space.com, Science News, and 3IAtlas for real-time updates');

        return operationId;
    }

    async handleMonitoring(command) {
        // Extract URL from command
        const urlMatch = command.match(/(?:monitor|watch)\s+(https?:\/\/[^\s]+)/i);
        if (urlMatch) {
            const url = urlMatch[1];
            const monitorId = await this.mqttClient.monitorPage(url);

            window.otacon.addMessage('FOXHOUND',
                `Started monitoring: ${url} (ID: ${monitorId})`);
            window.otacon.addMessage('FOXHOUND',
                'Will alert on content changes and new articles');

            return monitorId;
        }

        window.otacon.addMessage('OTACON', 'Please provide a URL to monitor');
        return null;
    }

    async handleMultiSite(command) {
        // Extract multiple URLs or use predefined sets
        const spaceUrls = [
            'https://www.nasa.gov/news',
            'https://www.space.com/news',
            'https://www.sciencenews.org/topic/space'
        ];

        const operationId = await this.mqttClient.coordinateScraping(spaceUrls, 'parallel');

        window.otacon.addMessage('FOXHOUND',
            `Coordinating multi-site scraping: ${spaceUrls.length} sources`);
        window.otacon.addMessage('FOXHOUND',
            'Using parallel processing for maximum speed');

        return operationId;
    }

    async handleIntelligentScrape(command) {
        const urlMatch = command.match(/(?:intelligent|smart)\s+scrape\s+(https?:\/\/[^\s]+)/i);
        if (urlMatch) {
            const url = urlMatch[1];
            const operationId = await this.mqttClient.intelligentScrape(url, {
                extractDynamicContent: true,
                handleAntiBot: true,
                captureScreenshots: true
            });

            window.otacon.addMessage('FOXHOUND',
                `Intelligent scraping initiated: ${url}`);
            window.otacon.addMessage('FOXHOUND',
                'Using AI-powered selector discovery and anti-bot measures');

            return operationId;
        }

        window.otacon.addMessage('OTACON', 'Please provide a URL for intelligent scraping');
        return null;
    }

    fallbackToBasic(command) {
        window.otacon.addMessage('OTACON',
            'Advanced MQTT features available. Try:');
        window.otacon.addMessage('OTACON',
            '• "advanced space search" - Multi-site space intelligence');
        window.otacon.addMessage('OTACON',
            '• "monitor [url]" - Real-time page monitoring');
        window.otacon.addMessage('OTACON',
            '• "intelligent scrape [url]" - AI-powered scraping');

        return null;
    }
}

// Global instances
window.enhancedMqttClient = new EnhancedMQTTClient();
window.enhancedCommandProcessor = new EnhancedCommandProcessor(window.enhancedMqttClient);