#!/usr/bin/env python3
"""
Local Dashboard MQTT Client Example
Demonstrates communication with AI Scraper VM via MQTT
"""

import paho.mqtt.client as mqtt
import json
import time
import threading
from datetime import datetime
from typing import Dict, Callable, Any

class LocalDashboardMQTT:
    """
    Local Dashboard MQTT Client for AI Scraper VM Communication
    
    Features:
    - Real-time communication with scraper VMs
    - User-isolated topics
    - Task management and progress tracking
    - Database query interface
    - Event-driven architecture
    """
    
    def __init__(self, user_id: str, broker_host: str, broker_port: int = 1883):
        self.user_id = user_id
        self.broker_host = broker_host
        self.broker_port = broker_port
        
        # MQTT Client setup
        self.client = mqtt.Client(
            client_id=f"dashboard-{user_id}-{int(time.time())}"
        )
        
        # Event handlers
        self.event_handlers: Dict[str, Callable] = {}
        
        # Setup callbacks
        self.client.on_connect = self.on_connect
        self.client.on_message = self.on_message
        self.client.on_disconnect = self.on_disconnect
        
        # Connection state
        self.connected = False
        
        # Active tasks and queries
        self.active_tasks = {}
        self.active_queries = {}
        
    def connect(self, username: str = None, password: str = None):
        """Connect to MQTT broker with optional authentication"""
        
        if username and password:
            self.client.username_pw_set(username, password)
            
        try:
            print(f"🔌 Connecting to MQTT broker at {self.broker_host}:{self.broker_port}")
            self.client.connect(self.broker_host, self.broker_port, 60)
            self.client.loop_start()
            return True
        except Exception as e:
            print(f"❌ Connection failed: {e}")
            return False
    
    def on_connect(self, client, userdata, flags, rc):
        """Callback for successful MQTT connection"""
        
        if rc == 0:
            self.connected = True
            print(f"✅ Connected to MQTT broker")
            
            # Subscribe to user-specific topics
            topics = [
                f"dashboard/{self.user_id}/+/+",
                f"scraper/{self.user_id}/+/+",
                f"db/{self.user_id}/+/+",
                f"system/global/status"
            ]
            
            for topic in topics:
                client.subscribe(topic)
                print(f"📡 Subscribed to: {topic}")
                
        else:
            print(f"❌ Connection failed with code {rc}")
    
    def on_disconnect(self, client, userdata, rc):
        """Callback for MQTT disconnection"""
        self.connected = False
        print(f"🔌 Disconnected from MQTT broker")
    
    def on_message(self, client, userdata, msg):
        """Route incoming MQTT messages to appropriate handlers"""
        
        try:
            topic_parts = msg.topic.split('/')
            
            if len(topic_parts) >= 4:
                component = topic_parts[2]  # scraper/db/system
                action = topic_parts[3]     # task_progress/query_results/etc
                
                # Parse message data
                data = json.loads(msg.payload.decode())
                
                # Route to component handlers
                if component == 'scraper':
                    self.handle_scraper_message(action, data, topic_parts)
                elif component == 'db':
                    self.handle_db_message(action, data, topic_parts)
                elif component == 'system':
                    self.handle_system_message(action, data, topic_parts)
                
                # Call custom event handlers
                event_key = f"{component}.{action}"
                if event_key in self.event_handlers:
                    self.event_handlers[event_key](data)
                    
        except Exception as e:
            print(f"❌ Error processing message: {e}")
    
    def handle_scraper_message(self, action: str, data: Dict, topic_parts: list):
        """Handle messages from scraper VMs"""
        
        if action == 'task_progress':
            task_id = data.get('task_id')
            progress = data.get('progress', 0)
            status = data.get('status', 'running')
            
            print(f"🔄 Task {task_id}: {progress}% - {status}")
            
            if task_id in self.active_tasks:
                self.active_tasks[task_id].update({
                    'progress': progress,
                    'status': status,
                    'last_update': datetime.now()
                })
        
        elif action == 'task_results':
            task_id = data.get('task_id')
            results = data.get('results', {})
            
            print(f"✅ Task {task_id} completed with {len(results)} results")
            
            if task_id in self.active_tasks:
                self.active_tasks[task_id].update({
                    'status': 'completed',
                    'results': results,
                    'completed_at': datetime.now()
                })
        
        elif action == 'vm_status':
            vm_id = data.get('vm_id')
            status = data.get('status')
            metrics = data.get('metrics', {})
            
            print(f"🖥️ VM {vm_id}: {status} - CPU: {metrics.get('cpu', 0)}%")
    
    def handle_db_message(self, action: str, data: Dict, topic_parts: list):
        """Handle messages from database"""
        
        if action == 'query_results':
            query_id = data.get('query_id')
            results = data.get('results', [])
            
            print(f"📊 Query {query_id}: {len(results)} results")
            
            if query_id in self.active_queries:
                self.active_queries[query_id].update({
                    'status': 'completed',
                    'results': results,
                    'completed_at': datetime.now()
                })
        
        elif action == 'data_updates':
            table = data.get('table')
            count = data.get('count', 0)
            
            print(f"💾 Database update: {count} records in {table}")
    
    def handle_system_message(self, action: str, data: Dict, topic_parts: list):
        """Handle system-wide messages"""
        
        if action == 'health':
            status = data.get('status')
            services = data.get('services', {})
            
            print(f"🏥 System health: {status}")
            for service, health in services.items():
                print(f"   {service}: {health}")
    
    def start_scraping_task(self, task_config: Dict) -> str:
        """
        Start a new scraping task
        
        Args:
            task_config: {
                'url': 'https://example.com',
                'selectors': {'title': 'h1', 'price': '.price'},
                'description': 'Natural language description',
                'options': {'headless': True, 'stealth': True}
            }
        
        Returns:
            task_id: Unique identifier for tracking
        """
        
        task_id = f"task-{int(time.time())}-{hash(task_config['url']) % 10000}"
        
        message = {
            'task_id': task_id,
            'url': task_config['url'],
            'selectors': task_config.get('selectors', {}),
            'ai_prompt': task_config.get('description', ''),
            'options': task_config.get('options', {}),
            'timestamp': datetime.now().isoformat(),
            'user_id': self.user_id
        }
        
        # Store task for tracking
        self.active_tasks[task_id] = {
            'config': task_config,
            'status': 'submitted',
            'progress': 0,
            'created_at': datetime.now()
        }
        
        # Publish task
        topic = f"dashboard/{self.user_id}/scraper/create_task"
        self.client.publish(
            topic,
            json.dumps(message),
            qos=2  # Ensure delivery
        )
        
        print(f"🚀 Started scraping task: {task_id}")
        return task_id
    
    def query_database(self, query: str, query_type: str = 'sql') -> str:
        """
        Query the database
        
        Args:
            query: SQL query or natural language
            query_type: 'sql' or 'natural'
        
        Returns:
            query_id: Unique identifier for tracking
        """
        
        query_id = f"query-{int(time.time())}-{hash(query) % 10000}"
        
        message = {
            'query_id': query_id,
            'query': query,
            'query_type': query_type,
            'timestamp': datetime.now().isoformat(),
            'user_id': self.user_id
        }
        
        # Store query for tracking
        self.active_queries[query_id] = {
            'query': query,
            'status': 'submitted',
            'created_at': datetime.now()
        }
        
        # Publish query
        topic = f"dashboard/{self.user_id}/db/query"
        self.client.publish(
            topic,
            json.dumps(message),
            qos=2
        )
        
        print(f"📊 Started database query: {query_id}")
        return query_id
    
    def scale_vms(self, target_count: int):
        """Request VM scaling"""
        
        message = {
            'action': 'scale',
            'target_count': target_count,
            'timestamp': datetime.now().isoformat(),
            'user_id': self.user_id
        }
        
        topic = f"dashboard/{self.user_id}/scraper/scale_vms"
        self.client.publish(topic, json.dumps(message), qos=1)
        
        print(f"⚖️ Requested VM scaling to {target_count} instances")
    
    def get_system_status(self):
        """Request system status update"""
        
        message = {
            'action': 'status_request',
            'timestamp': datetime.now().isoformat(),
            'user_id': self.user_id
        }
        
        topic = f"dashboard/{self.user_id}/system/status_request"
        self.client.publish(topic, json.dumps(message), qos=1)
        
        print("🏥 Requested system status")
    
    def add_event_handler(self, event_key: str, handler: Callable):
        """
        Add custom event handler
        
        Args:
            event_key: Format 'component.action' (e.g., 'scraper.task_results')
            handler: Function to call when event occurs
        """
        self.event_handlers[event_key] = handler
        print(f"🎯 Added event handler for: {event_key}")
    
    def get_active_tasks(self) -> Dict:
        """Get all active tasks with their status"""
        return self.active_tasks
    
    def get_active_queries(self) -> Dict:
        """Get all active queries with their status"""
        return self.active_queries
    
    def disconnect(self):
        """Disconnect from MQTT broker"""
        if self.connected:
            self.client.loop_stop()
            self.client.disconnect()
            print("🔌 Disconnected from MQTT broker")


def demo_usage():
    """Demonstrate dashboard MQTT client usage"""
    
    print("🎮 Local Dashboard MQTT Client Demo")
    print("=" * 40)
    
    # Initialize dashboard client
    dashboard = LocalDashboardMQTT(
        user_id="demo_user_123",
        broker_host="localhost"  # Change to your RunPod IP
    )
    
    # Add custom event handlers
    def on_task_complete(data):
        print(f"🎉 Custom handler: Task {data['task_id']} finished!")
    
    def on_new_data(data):
        print(f"💾 Custom handler: New data available in {data.get('table')}")
    
    dashboard.add_event_handler('scraper.task_results', on_task_complete)
    dashboard.add_event_handler('db.data_updates', on_new_data)
    
    # Connect to broker
    if dashboard.connect():
        
        # Wait for connection
        time.sleep(2)
        
        # Start a scraping task
        task_config = {
            'url': 'https://example.com',
            'selectors': {
                'title': 'h1',
                'description': 'p.description',
                'price': '.price'
            },
            'description': 'Scrape product information from example.com',
            'options': {
                'headless': False,
                'stealth': True
            }
        }
        
        task_id = dashboard.start_scraping_task(task_config)
        
        # Query database
        query_id = dashboard.query_database(
            "SELECT * FROM scraped_data WHERE url LIKE '%example.com%' ORDER BY created_at DESC LIMIT 10"
        )
        
        # Request system status
        dashboard.get_system_status()
        
        # Scale VMs
        dashboard.scale_vms(3)
        
        # Monitor for 30 seconds
        print("\n🔍 Monitoring for 30 seconds...")
        time.sleep(30)
        
        # Show status
        print(f"\n📊 Active Tasks: {len(dashboard.get_active_tasks())}")
        print(f"📊 Active Queries: {len(dashboard.get_active_queries())}")
        
        # Disconnect
        dashboard.disconnect()
    
    else:
        print("❌ Failed to connect to MQTT broker")


if __name__ == "__main__":
    demo_usage()