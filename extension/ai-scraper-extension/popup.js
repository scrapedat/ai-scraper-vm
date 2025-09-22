// AI Scraper Extension - Popup Script
// Controls the extension popup interface

class AIScraperPopup {
    constructor() {
        this.vmInstanceId = null;
        this.startTime = Date.now();
        this.commandsCount = 0;
        this.pagesAnalyzed = 0;
        
        this.initialize();
    }
    
    async initialize() {
        console.log('🖥️ AI Scraper Popup - Initializing...');
        
        // Setup event listeners
        this.setupEventListeners();
        
        // Load initial data
        await this.loadVMInfo();
        await this.loadCurrentPage();
        await this.updateMetrics();
        
        // Start periodic updates
        this.startPeriodicUpdates();
        
        console.log('✅ AI Scraper Popup ready');
    }
    
    setupEventListeners() {
        document.getElementById('analyze-page').addEventListener('click', () => {
            this.analyzePage();
        });
        
        document.getElementById('extract-data').addEventListener('click', () => {
            this.extractData();
        });
        
        document.getElementById('test-connection').addEventListener('click', () => {
            this.testConnection();
        });
        
        document.getElementById('view-logs').addEventListener('click', () => {
            this.viewLogs();
        });
    }
    
    async loadVMInfo() {
        try {
            const result = await chrome.storage.local.get(['vmInstanceId']);
            this.vmInstanceId = result.vmInstanceId || 'Unknown';
            
            // Display VM ID (shortened for UI)
            const shortId = this.vmInstanceId.length > 20 ? 
                this.vmInstanceId.substring(0, 20) + '...' : 
                this.vmInstanceId;
            document.getElementById('vm-id').textContent = shortId;
            
        } catch (error) {
            console.error('Failed to load VM info:', error);
            document.getElementById('vm-id').textContent = 'Error';
        }
    }
    
    async loadCurrentPage() {
        try {
            const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });
            if (tab) {
                const url = new URL(tab.url);
                document.getElementById('current-page').textContent = url.hostname;
                
                // Try to get page analysis data
                chrome.tabs.sendMessage(tab.id, { action: 'get_page_info' }, (response) => {
                    if (response && response.frameworks) {
                        document.getElementById('detected-framework').textContent = 
                            response.frameworks.join(', ') || 'None detected';
                    }
                });
            }
        } catch (error) {
            console.error('Failed to load current page:', error);
            document.getElementById('current-page').textContent = 'Unknown';
        }
    }
    
    async updateMetrics() {
        // Update uptime
        const uptime = Date.now() - this.startTime;
        const hours = Math.floor(uptime / 3600000);
        const minutes = Math.floor((uptime % 3600000) / 60000);
        const seconds = Math.floor((uptime % 60000) / 1000);
        
        document.getElementById('uptime').textContent = 
            `${hours.toString().padStart(2, '0')}:${minutes.toString().padStart(2, '0')}:${seconds.toString().padStart(2, '0')}`;
        
        // Update other metrics from storage
        try {
            const result = await chrome.storage.local.get(['commandsCount', 'pagesAnalyzed', 'lastActivity']);
            
            this.commandsCount = result.commandsCount || 0;
            this.pagesAnalyzed = result.pagesAnalyzed || 0;
            
            document.getElementById('commands-count').textContent = this.commandsCount;
            document.getElementById('pages-analyzed').textContent = this.pagesAnalyzed;
            
            if (result.lastActivity) {
                const lastActivity = new Date(result.lastActivity);
                const now = new Date();
                const diff = Math.floor((now - lastActivity) / 1000);
                
                if (diff < 60) {
                    document.getElementById('last-activity').textContent = `${diff}s ago`;
                } else if (diff < 3600) {
                    document.getElementById('last-activity').textContent = `${Math.floor(diff / 60)}m ago`;
                } else {
                    document.getElementById('last-activity').textContent = `${Math.floor(diff / 3600)}h ago`;
                }
            }
        } catch (error) {
            console.error('Failed to update metrics:', error);
        }
    }
    
    startPeriodicUpdates() {
        // Update metrics every second
        setInterval(() => {
            this.updateMetrics();
        }, 1000);
        
        // Update page info every 5 seconds
        setInterval(() => {
            this.loadCurrentPage();
        }, 5000);
    }
    
    async analyzePage() {
        try {
            this.setButtonState('analyze-page', false, '🔄 Analyzing...');
            
            const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });
            if (!tab) {
                throw new Error('No active tab found');
            }
            
            // Send analyze command to content script
            const response = await chrome.tabs.sendMessage(tab.id, {
                action: 'force_analyze'
            });
            
            if (response && response.success) {
                this.incrementCounter('pagesAnalyzed');
                this.updateLastActivity();
                this.showNotification('✅ Page analyzed successfully', 'success');
            } else {
                throw new Error('Analysis failed');
            }
            
        } catch (error) {
            console.error('Page analysis failed:', error);
            this.showNotification('❌ Analysis failed: ' + error.message, 'error');
        } finally {
            this.setButtonState('analyze-page', true, '🔍 Analyze Page');
        }
    }
    
    async extractData() {
        try {
            this.setButtonState('extract-data', false, '🔄 Extracting...');
            
            const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });
            if (!tab) {
                throw new Error('No active tab found');
            }
            
            // Send extraction command
            const response = await chrome.tabs.sendMessage(tab.id, {
                action: 'execute_ai_command',
                command: 'extract',
                params: {
                    selectors: {
                        title: 'h1, .title, [data-title]',
                        content: 'p, .content, .description',
                        links: 'a[href]',
                        images: 'img[src]'
                    }
                }
            });
            
            if (response && response.success) {
                this.incrementCounter('commandsCount');
                this.updateLastActivity();
                this.showNotification('✅ Data extracted successfully', 'success');
                
                // Could open a new tab with extracted data
                console.log('Extracted data:', response.result);
            } else {
                throw new Error('Extraction failed');
            }
            
        } catch (error) {
            console.error('Data extraction failed:', error);
            this.showNotification('❌ Extraction failed: ' + error.message, 'error');
        } finally {
            this.setButtonState('extract-data', true, '📊 Extract Data');
        }
    }
    
    async testConnection() {
        try {
            this.setButtonState('test-connection', false, '🔄 Testing...');
            
            // Test MQTT connection through background script
            const response = await chrome.runtime.sendMessage({
                action: 'test_mqtt_connection'
            });
            
            if (response && response.success) {
                this.updateConnectionStatus('connected');
                this.showNotification('✅ MQTT connection successful', 'success');
            } else {
                this.updateConnectionStatus('disconnected');
                throw new Error('MQTT connection failed');
            }
            
        } catch (error) {
            console.error('Connection test failed:', error);
            this.updateConnectionStatus('disconnected');
            this.showNotification('❌ Connection test failed: ' + error.message, 'error');
        } finally {
            this.setButtonState('test-connection', true, '📡 Test MQTT');
        }
    }
    
    async viewLogs() {
        try {
            // Open extension's internal logs page
            chrome.tabs.create({
                url: chrome.runtime.getURL('logs.html')
            });
        } catch (error) {
            console.error('Failed to open logs:', error);
            this.showNotification('❌ Failed to open logs', 'error');
        }
    }
    
    setButtonState(buttonId, enabled, text) {
        const button = document.getElementById(buttonId);
        button.disabled = !enabled;
        button.textContent = text;
    }
    
    updateConnectionStatus(status) {
        const statusText = document.getElementById('connection-status');
        const statusIndicator = document.getElementById('status-indicator');
        
        statusIndicator.className = 'status-indicator';
        
        switch (status) {
            case 'connected':
                statusText.textContent = 'Connected';
                statusIndicator.classList.add('status-connected');
                break;
            case 'disconnected':
                statusText.textContent = 'Disconnected';
                statusIndicator.classList.add('status-disconnected');
                break;
            case 'connecting':
                statusText.textContent = 'Connecting...';
                statusIndicator.classList.add('status-pending');
                break;
        }
    }
    
    async incrementCounter(counterName) {
        try {
            const result = await chrome.storage.local.get([counterName]);
            const newValue = (result[counterName] || 0) + 1;
            await chrome.storage.local.set({ [counterName]: newValue });
            
            if (counterName === 'commandsCount') {
                this.commandsCount = newValue;
            } else if (counterName === 'pagesAnalyzed') {
                this.pagesAnalyzed = newValue;
            }
        } catch (error) {
            console.error('Failed to increment counter:', error);
        }
    }
    
    async updateLastActivity() {
        try {
            await chrome.storage.local.set({ lastActivity: Date.now() });
        } catch (error) {
            console.error('Failed to update last activity:', error);
        }
    }
    
    showNotification(message, type) {
        // Create temporary notification
        const notification = document.createElement('div');
        notification.style.cssText = `
            position: fixed;
            top: 10px;
            left: 10px;
            right: 10px;
            padding: 10px;
            border-radius: 6px;
            font-size: 12px;
            font-weight: 500;
            z-index: 1000;
            animation: slideDown 0.3s ease;
            ${type === 'success' ? 'background: rgba(76, 175, 80, 0.9);' : 'background: rgba(244, 67, 54, 0.9);'}
        `;
        notification.textContent = message;
        
        document.body.appendChild(notification);
        
        // Remove after 3 seconds
        setTimeout(() => {
            notification.style.animation = 'slideUp 0.3s ease';
            setTimeout(() => {
                if (notification.parentNode) {
                    notification.parentNode.removeChild(notification);
                }
            }, 300);
        }, 3000);
    }
}

// Add CSS animations
const style = document.createElement('style');
style.textContent = `
    @keyframes slideDown {
        from { transform: translateY(-100%); opacity: 0; }
        to { transform: translateY(0); opacity: 1; }
    }
    @keyframes slideUp {
        from { transform: translateY(0); opacity: 1; }
        to { transform: translateY(-100%); opacity: 0; }
    }
`;
document.head.appendChild(style);

// Initialize popup when DOM is ready
document.addEventListener('DOMContentLoaded', () => {
    new AIScraperPopup();
});