// AI Scraper Extension - Stealth Injection Script
// Based on enhanced stealth capabilities from projects folder

(function() {
    'use strict';
    
    console.log('🥷 AI Scraper - Stealth Mode Activated');
    
    // Inject Chrome runtime evasion (from projects/chrome.runtime.js)
    const injectChromeRuntime = () => {
        const STATIC_DATA = {
            "OnInstalledReason": {
                "CHROME_UPDATE": "chrome_update",
                "INSTALL": "install", 
                "SHARED_MODULE_UPDATE": "shared_module_update",
                "UPDATE": "update"
            },
            "PlatformOs": {
                "ANDROID": "android",
                "CROS": "cros", 
                "LINUX": "linux",
                "MAC": "mac",
                "OPENBSD": "openbsd",
                "WIN": "win"
            }
        };
        
        if (!window.chrome) {
            Object.defineProperty(window, 'chrome', {
                writable: true,
                enumerable: true,
                configurable: false,
                value: {}
            });
        }
        
        if (!window.chrome.runtime) {
            Object.defineProperty(window.chrome, 'runtime', {
                writable: true,
                enumerable: true,
                configurable: false,
                value: {
                    OnInstalledReason: STATIC_DATA.OnInstalledReason,
                    PlatformOs: STATIC_DATA.PlatformOs,
                    connect: function() { return {} },
                    sendMessage: function() { return {} }
                }
            });
        }
    };
    
    // Hide automation indicators
    const hideAutomationIndicators = () => {
        // Remove webdriver property
        Object.defineProperty(navigator, 'webdriver', {
            get: () => undefined
        });
        
        // Override automation-related properties
        const originalQuery = window.navigator.permissions.query;
        window.navigator.permissions.query = (parameters) => (
            parameters.name === 'notifications' ?
                Promise.resolve({ state: Notification.permission }) :
                originalQuery(parameters)
        );
        
        // Hide Chrome automation extensions
        const getPrototype = Object.getPrototypeOf;
        Object.getPrototypeOf = function(obj) {
            const proto = getPrototype(obj);
            if (proto && proto.constructor && proto.constructor.name === 'HTMLElement') {
                delete proto.constructor.prototype.webdriver;
            }
            return proto;
        };
    };
    
    // Enhance user agent naturalness
    const enhanceUserAgent = () => {
        // Add natural browser plugins
        const originalPlugins = navigator.plugins;
        Object.defineProperty(navigator, 'plugins', {
            get: () => {
                return {
                    ...originalPlugins,
                    length: 3,
                    0: { name: 'Chrome PDF Plugin' },
                    1: { name: 'Chrome PDF Viewer' },
                    2: { name: 'Native Client' }
                };
            }
        });
        
        // Add natural language preferences
        Object.defineProperty(navigator, 'languages', {
            get: () => ['en-US', 'en']
        });
    };
    
    // Override timing functions to avoid detection
    const maskTimingPatterns = () => {
        const originalSetTimeout = window.setTimeout;
        const originalSetInterval = window.setInterval;
        
        window.setTimeout = function(callback, delay, ...args) {
            // Add small random variance to timing
            const variance = Math.random() * 10 - 5;
            return originalSetTimeout(callback, delay + variance, ...args);
        };
        
        window.setInterval = function(callback, delay, ...args) {
            const variance = Math.random() * 50 - 25;
            return originalSetInterval(callback, delay + variance, ...args);
        };
    };
    
    // Override canvas fingerprinting
    const maskCanvasFingerprinting = () => {
        const originalToDataURL = HTMLCanvasElement.prototype.toDataURL;
        const originalGetImageData = CanvasRenderingContext2D.prototype.getImageData;
        
        HTMLCanvasElement.prototype.toDataURL = function(type, encoderOptions) {
            // Add slight noise to canvas output
            const imageData = this.getContext('2d').getImageData(0, 0, this.width, this.height);
            for (let i = 0; i < imageData.data.length; i += 4) {
                imageData.data[i] += Math.random() * 2 - 1; // Red
                imageData.data[i + 1] += Math.random() * 2 - 1; // Green  
                imageData.data[i + 2] += Math.random() * 2 - 1; // Blue
            }
            this.getContext('2d').putImageData(imageData, 0, 0);
            return originalToDataURL.call(this, type, encoderOptions);
        };
    };
    
    // Override WebGL fingerprinting
    const maskWebGLFingerprinting = () => {
        const originalGetParameter = WebGLRenderingContext.prototype.getParameter;
        
        WebGLRenderingContext.prototype.getParameter = function(parameter) {
            // Randomize WebGL parameters slightly
            const result = originalGetParameter.call(this, parameter);
            
            if (parameter === this.RENDERER || parameter === this.VENDOR) {
                // Return generic values
                return parameter === this.RENDERER ? 'Intel Iris OpenGL Engine' : 'Intel Inc.';
            }
            
            return result;
        };
    };
    
    // Mouse movement humanization
    const humanizeMouseMovement = () => {
        let lastMouseEvent = null;
        
        document.addEventListener('mousemove', (event) => {
            if (lastMouseEvent) {
                const timeDiff = event.timeStamp - lastMouseEvent.timeStamp;
                const distance = Math.sqrt(
                    Math.pow(event.clientX - lastMouseEvent.clientX, 2) +
                    Math.pow(event.clientY - lastMouseEvent.clientY, 2)
                );
                
                // Add natural variance to mouse movement
                if (timeDiff < 16 && distance > 50) {
                    // Too fast and too straight - add slight delay
                    event.stopPropagation();
                    setTimeout(() => {
                        document.elementFromPoint(event.clientX, event.clientY)?.dispatchEvent(
                            new MouseEvent('mousemove', event)
                        );
                    }, Math.random() * 10);
                }
            }
            lastMouseEvent = event;
        }, true);
    };
    
    // Override audio context fingerprinting
    const maskAudioFingerprinting = () => {
        const originalCreateAnalyser = AudioContext.prototype.createAnalyser;
        
        AudioContext.prototype.createAnalyser = function() {
            const analyser = originalCreateAnalyser.call(this);
            const originalGetFloatFrequencyData = analyser.getFloatFrequencyData;
            
            analyser.getFloatFrequencyData = function(array) {
                originalGetFloatFrequencyData.call(this, array);
                // Add slight noise to audio fingerprint
                for (let i = 0; i < array.length; i++) {
                    array[i] += Math.random() * 0.0001 - 0.00005;
                }
            };
            
            return analyser;
        };
    };
    
    // Apply all stealth measures
    injectChromeRuntime();
    hideAutomationIndicators();
    enhanceUserAgent();
    maskTimingPatterns();
    maskCanvasFingerprinting();
    maskWebGLFingerprinting();
    humanizeMouseMovement();
    maskAudioFingerprinting();
    
    // Signal that stealth injection is complete
    window.postMessage({ type: 'AI_SCRAPER_STEALTH_READY' }, '*');
    
    console.log('✅ AI Scraper - Stealth measures applied successfully');
    
})();