// AI Scraper Extension - Content Script
// Injected into every page for DOM manipulation and data extraction

class AIScraperContentScript {
    constructor() {
        this.vmInstanceId = null;
        this.pageAnalyzed = false;
        this.domObserver = null;
        this.activeOperations = new Map();
        
        this.initialize();
    }
    
    async initialize() {
        console.log('🕷️ AI Scraper Content Script - Initializing...');
        
        // Get VM instance ID from background
        this.vmInstanceId = await this.getVMInstanceId();
        
        // Inject stealth scripts
        this.injectStealthScripts();
        
        // Setup DOM monitoring
        this.setupDOMMonitoring();
        
        // Setup message listener for AI commands
        this.setupMessageListener();
        
        // Analyze page when ready
        if (document.readyState === 'loading') {
            document.addEventListener('DOMContentLoaded', () => this.analyzePage());
        } else {
            this.analyzePage();
        }
        
        console.log(`✅ AI Scraper Content Script ready - VM: ${this.vmInstanceId}`);
    }
    
    async getVMInstanceId() {
        return new Promise((resolve) => {
            chrome.runtime.sendMessage({ action: 'get_vm_id' }, (response) => {
                resolve(response?.vmInstanceId || 'unknown');
            });
        });
    }
    
    injectStealthScripts() {
        // Inject stealth capabilities from projects folder
        const script = document.createElement('script');
        script.src = chrome.runtime.getURL('inject.js');
        script.onload = function() {
            this.remove();
        };
        (document.head || document.documentElement).appendChild(script);
    }
    
    setupDOMMonitoring() {
        // Monitor DOM changes for dynamic content
        this.domObserver = new MutationObserver((mutations) => {
            this.handleDOMChanges(mutations);
        });
        
        this.domObserver.observe(document.body || document.documentElement, {
            childList: true,
            subtree: true,
            attributes: true,
            attributeOldValue: true
        });
    }
    
    setupMessageListener() {
        chrome.runtime.onMessage.addListener((message, sender, sendResponse) => {
            this.handleAICommand(message, sendResponse);
            return true; // Keep channel open for async response
        });
    }
    
    async analyzePage() {
        if (this.pageAnalyzed) return;
        
        try {
            console.log('🔍 Analyzing page structure...');
            
            const structure = {
                url: window.location.href,
                title: document.title,
                timestamp: Date.now(),
                
                // Basic page info
                meta: this.extractMetaData(),
                
                // Interactive elements
                forms: this.analyzeForms(),
                buttons: this.analyzeButtons(),
                inputs: this.analyzeInputs(),
                links: this.analyzeLinks(),
                
                // Content structure
                headings: this.analyzeHeadings(),
                images: this.analyzeImages(),
                tables: this.analyzeTables(),
                
                // Framework detection
                frameworks: this.detectFrameworks(),
                
                // Accessibility info
                accessibility: this.analyzeAccessibility(),
                
                // Performance metrics
                performance: this.gatherPerformanceMetrics()
            };
            
            // Send structure to background script
            await this.sendToBackground('dom_structure', structure);
            
            this.pageAnalyzed = true;
            console.log('✅ Page analysis complete');
            
        } catch (error) {
            console.error('❌ Page analysis failed:', error);
            await this.sendToBackground('error_report', error);
        }
    }
    
    extractMetaData() {
        const meta = {};
        
        // Basic meta tags
        const metaTags = document.querySelectorAll('meta');
        metaTags.forEach(tag => {
            const name = tag.getAttribute('name') || tag.getAttribute('property');
            const content = tag.getAttribute('content');
            if (name && content) {
                meta[name] = content;
            }
        });
        
        // Viewport info
        const viewport = document.querySelector('meta[name="viewport"]');
        meta.viewport = viewport ? viewport.getAttribute('content') : null;
        
        return meta;
    }
    
    analyzeForms() {
        const forms = [];
        document.querySelectorAll('form').forEach((form, index) => {
            forms.push({
                index: index,
                id: form.id || null,
                action: form.action || null,
                method: form.method || 'get',
                inputs: this.getFormInputs(form),
                selector: this.generateSelector(form)
            });
        });
        return forms;
    }
    
    getFormInputs(form) {
        const inputs = [];
        form.querySelectorAll('input, select, textarea').forEach(input => {
            inputs.push({
                type: input.type || input.tagName.toLowerCase(),
                name: input.name || null,
                id: input.id || null,
                placeholder: input.placeholder || null,
                required: input.required || false,
                selector: this.generateSelector(input)
            });
        });
        return inputs;
    }
    
    analyzeButtons() {
        const buttons = [];
        document.querySelectorAll('button, input[type="button"], input[type="submit"]').forEach((btn, index) => {
            buttons.push({
                index: index,
                text: btn.textContent?.trim() || btn.value || '',
                type: btn.type || 'button',
                id: btn.id || null,
                className: btn.className || null,
                selector: this.generateSelector(btn)
            });
        });
        return buttons;
    }
    
    analyzeInputs() {
        const inputs = [];
        document.querySelectorAll('input').forEach((input, index) => {
            inputs.push({
                index: index,
                type: input.type || 'text',
                name: input.name || null,
                id: input.id || null,
                placeholder: input.placeholder || null,
                value: input.value || null,
                selector: this.generateSelector(input)
            });
        });
        return inputs;
    }
    
    analyzeLinks() {
        const links = [];
        document.querySelectorAll('a[href]').forEach((link, index) => {
            links.push({
                index: index,
                href: link.href,
                text: link.textContent?.trim() || '',
                target: link.target || null,
                internal: this.isInternalLink(link.href),
                selector: this.generateSelector(link)
            });
        });
        return links;
    }
    
    analyzeHeadings() {
        const headings = [];
        document.querySelectorAll('h1, h2, h3, h4, h5, h6').forEach((heading, index) => {
            headings.push({
                index: index,
                level: parseInt(heading.tagName.substring(1)),
                text: heading.textContent?.trim() || '',
                id: heading.id || null,
                selector: this.generateSelector(heading)
            });
        });
        return headings;
    }
    
    analyzeImages() {
        const images = [];
        document.querySelectorAll('img').forEach((img, index) => {
            images.push({
                index: index,
                src: img.src || null,
                alt: img.alt || null,
                title: img.title || null,
                width: img.width || null,
                height: img.height || null,
                selector: this.generateSelector(img)
            });
        });
        return images;
    }
    
    analyzeTables() {
        const tables = [];
        document.querySelectorAll('table').forEach((table, index) => {
            const rows = table.querySelectorAll('tr').length;
            const cols = table.querySelector('tr')?.querySelectorAll('td, th').length || 0;
            
            tables.push({
                index: index,
                rows: rows,
                columns: cols,
                hasHeaders: !!table.querySelector('th'),
                id: table.id || null,
                selector: this.generateSelector(table)
            });
        });
        return tables;
    }
    
    detectFrameworks() {
        const frameworks = [];
        
        // React
        if (window.React || document.querySelector('[data-reactroot]')) {
            frameworks.push('React');
        }
        
        // Vue
        if (window.Vue || document.querySelector('[data-v-]')) {
            frameworks.push('Vue.js');
        }
        
        // Angular
        if (window.angular || document.querySelector('[ng-app]')) {
            frameworks.push('Angular');
        }
        
        // jQuery
        if (window.jQuery || window.$) {
            frameworks.push('jQuery');
        }
        
        // Check for common frameworks in scripts
        const scripts = Array.from(document.querySelectorAll('script[src]'));
        scripts.forEach(script => {
            const src = script.src.toLowerCase();
            if (src.includes('bootstrap')) frameworks.push('Bootstrap');
            if (src.includes('tailwind')) frameworks.push('Tailwind CSS');
            if (src.includes('material')) frameworks.push('Material UI');
        });
        
        return [...new Set(frameworks)]; // Remove duplicates
    }
    
    analyzeAccessibility() {
        return {
            hasSkipLinks: !!document.querySelector('a[href="#main"], a[href="#content"]'),
            hasAltAttributes: document.querySelectorAll('img:not([alt])').length === 0,
            hasHeadingStructure: document.querySelector('h1') !== null,
            hasFormLabels: this.checkFormLabels(),
            colorContrast: 'unknown' // Would need more complex analysis
        };
    }
    
    checkFormLabels() {
        const inputs = document.querySelectorAll('input, select, textarea');
        let labeled = 0;
        
        inputs.forEach(input => {
            if (input.labels?.length > 0 || input.getAttribute('aria-label') || input.getAttribute('aria-labelledby')) {
                labeled++;
            }
        });
        
        return inputs.length > 0 ? (labeled / inputs.length) : 1;
    }
    
    gatherPerformanceMetrics() {
        if (!window.performance) return null;
        
        const navigation = performance.getEntriesByType('navigation')[0];
        return {
            loadTime: navigation ? Math.round(navigation.loadEventEnd - navigation.loadEventStart) : null,
            domContentLoaded: navigation ? Math.round(navigation.domContentLoadedEventEnd - navigation.domContentLoadedEventStart) : null,
            resourceCount: performance.getEntriesByType('resource').length
        };
    }
    
    generateSelector(element) {
        // Generate unique CSS selector for element
        if (element.id) {
            return `#${element.id}`;
        }
        
        let selector = element.tagName.toLowerCase();
        
        if (element.className) {
            const classes = element.className.split(' ').filter(c => c.length > 0);
            if (classes.length > 0) {
                selector += '.' + classes.join('.');
            }
        }
        
        // Add index if needed for uniqueness
        const siblings = element.parentElement?.querySelectorAll(selector);
        if (siblings && siblings.length > 1) {
            const index = Array.from(siblings).indexOf(element);
            selector += `:nth-of-type(${index + 1})`;
        }
        
        return selector;
    }
    
    isInternalLink(href) {
        try {
            const url = new URL(href);
            return url.hostname === window.location.hostname;
        } catch {
            return true; // Relative links are internal
        }
    }
    
    handleDOMChanges(mutations) {
        // Handle dynamic content changes
        const significantChanges = mutations.some(mutation => 
            mutation.type === 'childList' && mutation.addedNodes.length > 0
        );
        
        if (significantChanges) {
            // Debounce re-analysis
            clearTimeout(this.reanalysisTimeout);
            this.reanalysisTimeout = setTimeout(() => {
                this.pageAnalyzed = false;
                this.analyzePage();
            }, 1000);
        }
    }
    
    async handleAICommand(message, sendResponse) {
        if (message.action !== 'execute_ai_command') return;
        
        try {
            const { operationId, command, params } = message;
            console.log(`🤖 Executing AI command: ${command}`, params);
            
            let result;
            
            switch (command) {
                case 'click':
                    result = await this.executeClick(params.selector);
                    break;
                    
                case 'fill':
                    result = await this.executeFill(params.selector, params.value);
                    break;
                    
                case 'extract':
                    result = await this.executeExtraction(params.selectors);
                    break;
                    
                case 'scroll':
                    result = await this.executeScroll(params.direction, params.amount);
                    break;
                    
                case 'wait':
                    result = await this.executeWait(params.selector, params.timeout);
                    break;
                    
                default:
                    throw new Error(`Unknown command: ${command}`);
            }
            
            // Report interaction
            await this.sendToBackground('page_interaction', {
                operationId,
                command,
                params,
                result,
                timestamp: Date.now()
            });
            
            sendResponse({ success: true, result });
            
        } catch (error) {
            console.error('❌ AI command failed:', error);
            await this.sendToBackground('error_report', error);
            sendResponse({ success: false, error: error.message });
        }
    }
    
    async executeClick(selector) {
        const element = document.querySelector(selector);
        if (!element) throw new Error(`Element not found: ${selector}`);
        
        // Simulate human-like click
        element.scrollIntoView({ behavior: 'smooth', block: 'center' });
        await this.sleep(100);
        
        element.click();
        
        return { action: 'click', selector, timestamp: Date.now() };
    }
    
    async executeFill(selector, value) {
        const element = document.querySelector(selector);
        if (!element) throw new Error(`Input element not found: ${selector}`);
        
        // Clear existing value
        element.focus();
        element.select();
        
        // Type with human-like delays
        element.value = '';
        for (let char of value) {
            element.value += char;
            element.dispatchEvent(new Event('input', { bubbles: true }));
            await this.sleep(50 + Math.random() * 50);
        }
        
        element.dispatchEvent(new Event('change', { bubbles: true }));
        element.blur();
        
        return { action: 'fill', selector, value, timestamp: Date.now() };
    }
    
    async executeExtraction(selectors) {
        const results = {};
        
        for (const [key, selector] of Object.entries(selectors)) {
            const elements = document.querySelectorAll(selector);
            
            if (elements.length === 0) {
                results[key] = null;
            } else if (elements.length === 1) {
                results[key] = this.extractElementData(elements[0]);
            } else {
                results[key] = Array.from(elements).map(el => this.extractElementData(el));
            }
        }
        
        return { action: 'extract', results, timestamp: Date.now() };
    }
    
    extractElementData(element) {
        return {
            text: element.textContent?.trim() || '',
            html: element.innerHTML,
            attributes: this.getElementAttributes(element),
            tag: element.tagName.toLowerCase(),
            visible: this.isElementVisible(element)
        };
    }
    
    getElementAttributes(element) {
        const attrs = {};
        for (let attr of element.attributes) {
            attrs[attr.name] = attr.value;
        }
        return attrs;
    }
    
    isElementVisible(element) {
        const rect = element.getBoundingClientRect();
        return rect.width > 0 && rect.height > 0;
    }
    
    async executeScroll(direction, amount) {
        const scrollOptions = { behavior: 'smooth' };
        
        switch (direction) {
            case 'down':
                window.scrollBy({ top: amount || 500, ...scrollOptions });
                break;
            case 'up':
                window.scrollBy({ top: -(amount || 500), ...scrollOptions });
                break;
            case 'top':
                window.scrollTo({ top: 0, ...scrollOptions });
                break;
            case 'bottom':
                window.scrollTo({ top: document.body.scrollHeight, ...scrollOptions });
                break;
        }
        
        return { action: 'scroll', direction, amount, timestamp: Date.now() };
    }
    
    async executeWait(selector, timeout = 5000) {
        const startTime = Date.now();
        
        while (Date.now() - startTime < timeout) {
            if (document.querySelector(selector)) {
                return { action: 'wait', selector, found: true, elapsed: Date.now() - startTime };
            }
            await this.sleep(100);
        }
        
        throw new Error(`Element not found within timeout: ${selector}`);
    }
    
    sleep(ms) {
        return new Promise(resolve => setTimeout(resolve, ms));
    }
    
    async sendToBackground(action, data) {
        return new Promise((resolve) => {
            chrome.runtime.sendMessage({ action, data }, (response) => {
                resolve(response);
            });
        });
    }
}

// Initialize content script
const aiScraperContentScript = new AIScraperContentScript();