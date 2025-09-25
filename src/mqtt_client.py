"""
Enhanced MQTT Client for AI Scraper VM
Handles communication between browser extension and AI orchestrator
"""

import time
import json
import asyncio
import logging
from typing import Dict, Any, Callable, Optional
try:
    import paho.mqtt.client as mqtt
except ImportError:
    raise ImportError("Please install paho-mqtt with: pip install paho-mqtt")

logger = logging.getLogger(__name__)
import json
import logging
import asyncio
from typing import Dict, Any, Callable, Optional
import paho.mqtt.client as mqtt

logger = logging.getLogger(__name__)

# Topic constants from MQTT_ARCHITECTURE.md for AI pub/sub
TOPICS = {
    'scrape_request': 'scraper/request',
    'scrape_response': 'scraper/response',
    'dom_structure': 'scraper/dom/structure',
    'ai_commands': 'scraper/ai/commands',  # From architecture.md example
    'health_check': 'scraper/health',
    # ...existing topics...
}

class ScraperMQTTClient:
    """MQTT client for AI scraper communication"""
    
    def __init__(self, broker_host: str = "localhost", broker_port: int = 1883):
        self.broker_host = broker_host
        self.broker_port = broker_port
        self.client = None
        self.connected = False
        
        # Topic structure for scraper operations
        self.topics = {
            # Core scraping operations
            'scrape_request': 'scraper/request',
            'scrape_response': 'scraper/response', 
            'scrape_status': 'scraper/status',
            
            # DOM and page events
            'dom_structure': 'scraper/dom/structure',
            'dom_changes': 'scraper/dom/changes',
            'page_events': 'scraper/page/events',
            
            # AI commands to browser
            'ai_commands': 'scraper/ai/commands',
            'ai_responses': 'scraper/ai/responses',
            
            # Monitoring and health
            'health_check': 'scraper/health',
            'error_reports': 'scraper/errors'
        }
        
        self.message_handlers: Dict[str, Callable] = {}
        self.active_operations: Dict[str, Any] = {}
        
    def on_connect(self, client, userdata, flags, rc):
        """Callback for when client connects to broker"""
        if rc == 0:
            self.connected = True
            logger.info("Connected to MQTT broker")
            
            # Subscribe to all relevant topics
            for topic_name, topic in self.topics.items():
                client.subscribe(topic)
                logger.info(f"Subscribed to {topic}")
        else:
            logger.error(f"Failed to connect to MQTT broker: {rc}")
    
    def on_disconnect(self, client, userdata, rc):
        """Callback for when client disconnects"""
        self.connected = False
        logger.warning("Disconnected from MQTT broker")
    
    def on_message(self, client, userdata, msg):
        """Handle incoming MQTT messages"""
        try:
            topic = msg.topic
            payload = json.loads(msg.payload.decode())
            
            logger.info(f"Received message on {topic}")
            
            # Route message to appropriate handler
            if topic in self.message_handlers:
                self.message_handlers[topic](payload)
            else:
                logger.warning(f"No handler for topic: {topic}")
                
        except Exception as e:
            logger.error(f"Error processing MQTT message: {e}")
    
    def connect(self):
        """Connect to MQTT broker"""
        try:
            self.client = mqtt.Client()
            self.client.on_connect = self.on_connect
            self.client.on_disconnect = self.on_disconnect
            self.client.on_message = self.on_message
            
            self.client.connect(self.broker_host, self.broker_port, 60)
            self.client.loop_start()
            
            # Wait for connection
            timeout = 10
            while not self.connected and timeout > 0:
                asyncio.sleep(0.1)
                timeout -= 0.1
                
            return self.connected
            
        except Exception as e:
            logger.error(f"Failed to connect to MQTT broker: {e}")
            return False
    
    def disconnect(self):
        """Disconnect from MQTT broker"""
        if self.client:
            self.client.loop_stop()
            self.client.disconnect()
            
    def subscribe_to_topic(self, topic: str, handler: Callable):
        """Subscribe to a specific topic with handler"""
        self.message_handlers[topic] = handler
        if self.connected:
            self.client.subscribe(topic)
    
    def publish_message(self, topic: str, message: Dict[str, Any]) -> bool:
        """Publish message to topic"""
        try:
            if not self.connected:
                logger.error("Not connected to MQTT broker")
                return False
                
            payload = json.dumps(message)
            result = self.client.publish(topic, payload)
            
            if result.rc == mqtt.MQTT_ERR_SUCCESS:
                logger.debug(f"Published to {topic}: {message}")
                return True
            else:
                logger.error(f"Failed to publish to {topic}: {mqtt.error_string(result.rc)}")
                return False
                
        except Exception as e:
            logger.error(f"Error publishing message: {e}")
            return False
            
    def send_scrape_request(self, request_id: str, url: str, config: Dict[str, Any]) -> bool:
        """Send scraping request to browser extension"""
        message = {
            'request_id': request_id,
            'url': url,
            'config': config,
            'timestamp': asyncio.get_event_loop().time()
        }
        return self.publish_message(self.topics['scrape_request'], message)
    
    def send_ai_command(self, command: str, params: Dict[str, Any]) -> bool:
        """Send AI command to browser"""
        message = {
            'command': command,
            'params': params,
            'timestamp': asyncio.get_event_loop().time()
        }
        return self.publish_message(self.topics['ai_commands'], message)
    
    def report_status(self, status: str, details: Dict[str, Any] = None) -> bool:
        """Report scraper status"""
        message = {
            'status': status,
            'details': details or {},
            'timestamp': asyncio.get_event_loop().time()
        }
        return self.publish_message(self.topics['scrape_status'], message)