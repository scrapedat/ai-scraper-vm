"""
AI-Powered Web Scraper
Integrates with browser extension via MQTT for intelligent scraping
"""
import asyncio
import logging
import json
from typing import Dict, Any, List, Optional
from playwright.async_api import async_playwright, Browser, Page
from .mqtt_client import ScraperMQTTClient

logger = logging.getLogger(__name__)

class AIWebScraper:
    """AI-powered web scraper with browser automation"""
    
    def __init__(self, mqtt_client: ScraperMQTTClient):
        self.mqtt_client = mqtt_client
        self.browser: Optional[Browser] = None
        self.pages: Dict[str, Page] = {}
        self.scraping_sessions: Dict[str, Dict] = {}
        
        # Setup MQTT handlers
        self.setup_mqtt_handlers()
    
    def setup_mqtt_handlers(self):
        """Setup MQTT message handlers"""
        self.mqtt_client.subscribe_to_topic(
            self.mqtt_client.topics['dom_structure'], 
            self.handle_dom_structure
        )
        self.mqtt_client.subscribe_to_topic(
            self.mqtt_client.topics['scrape_response'],
            self.handle_scrape_response
        )
        self.mqtt_client.subscribe_to_topic(
            self.mqtt_client.topics['page_events'],
            self.handle_page_events
        )
    
    async def initialize(self):
        """Initialize the scraper with browser"""
        try:
            playwright = await async_playwright().start()
            self.browser = await playwright.chromium.connect_over_cdp(
                "http://localhost:9222"
            )
            logger.info("Connected to Chrome browser via CDP")
            return True
        except Exception as e:
            logger.error(f"Failed to initialize browser: {e}")
            return False
    
    async def scrape_website(self, url: str, config: Dict[str, Any]) -> Dict[str, Any]:
        """Scrape a website using AI-driven approach"""
        request_id = f"scrape_{asyncio.get_event_loop().time()}"
        
        # Create scraping session
        session = {
            'request_id': request_id,
            'url': url,
            'config': config,
            'status': 'started',
            'results': {},
            'errors': []
        }
        self.scraping_sessions[request_id] = session
        
        try:
            # Create new page
            page = await self.browser.new_page()
            self.pages[request_id] = page
            
            # Navigate to URL
            await page.goto(url)
            logger.info(f"Navigated to {url}")
            
            # Send scrape request via MQTT to extension
            self.mqtt_client.send_scrape_request(request_id, url, config)
            
            # Wait for response or timeout
            timeout = config.get('timeout', 30)
            await self.wait_for_scrape_completion(request_id, timeout)
            
            # Get final results
            results = self.scraping_sessions[request_id]['results']
            
            # Cleanup
            await page.close()
            del self.pages[request_id]
            del self.scraping_sessions[request_id]
            
            return results
            
        except Exception as e:
            logger.error(f"Scraping failed for {url}: {e}")
            session['errors'].append(str(e))
            return {'error': str(e)}
    
    async def wait_for_scrape_completion(self, request_id: str, timeout: int):
        """Wait for scraping to complete"""
        elapsed = 0
        while elapsed < timeout:
            session = self.scraping_sessions.get(request_id)
            if session and session['status'] == 'completed':
                return
            await asyncio.sleep(1)
            elapsed += 1
        
        # Timeout reached
        if request_id in self.scraping_sessions:
            self.scraping_sessions[request_id]['status'] = 'timeout'
    
    def handle_dom_structure(self, message: Dict[str, Any]):
        """Handle DOM structure from extension"""
        request_id = message.get('request_id')
        if request_id in self.scraping_sessions:
            session = self.scraping_sessions[request_id]
            session['results']['dom_structure'] = message.get('structure', {})
            logger.info(f"Received DOM structure for {request_id}")
    
    def handle_scrape_response(self, message: Dict[str, Any]):
        """Handle scrape response from extension"""
        request_id = message.get('request_id')
        if request_id in self.scraping_sessions:
            session = self.scraping_sessions[request_id]
            session['results'].update(message.get('data', {}))
            session['status'] = 'completed'
            logger.info(f"Scraping completed for {request_id}")
    
    def handle_page_events(self, message: Dict[str, Any]):
        """Handle page events from extension"""
        event_type = message.get('event_type')
        logger.info(f"Page event: {event_type}")
    
    async def send_ai_action(self, action: str, params: Dict[str, Any]) -> bool:
        """Send AI action to browser extension"""
        return self.mqtt_client.send_ai_command(action, params)
    
    async def click_element(self, selector: str) -> bool:
        """AI command: click element"""
        return await self.send_ai_action('click', {'selector': selector})
    
    async def fill_input(self, selector: str, text: str) -> bool:
        """AI command: fill input field"""
        return await self.send_ai_action('fill', {'selector': selector, 'text': text})
    
    async def extract_data(self, selectors: Dict[str, str]) -> bool:
        """AI command: extract data using selectors"""
        return await self.send_ai_action('extract', {'selectors': selectors})
    
    async def analyze_page_structure(self) -> bool:
        """AI command: analyze page structure"""
        return await self.send_ai_action('analyze', {})
    
    async def cleanup(self):
        """Cleanup resources"""
        if self.browser:
            await self.browser.close()
            logger.info("Browser closed")