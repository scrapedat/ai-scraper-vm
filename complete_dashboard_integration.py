#!/usr/bin/env python3
"""
Complete Dashboard + DNA Integration Example
Shows how local dashboard uses DNA intelligence via MQTT
"""

import asyncio
import json
import time
from datetime import datetime
from intelligent_dna_system import IntelligentScrapingOrchestrator
from dashboard_mqtt_client import LocalDashboardMQTT

class IntelligentDashboardIntegration:
    """
    Integration layer that combines Dashboard MQTT + DNA Intelligence
    This is what your local dashboard app would implement
    """
    
    def __init__(self, user_id: str):
        self.user_id = user_id
        self.orchestrator = IntelligentScrapingOrchestrator()
        self.dashboard_mqtt = None
        
    async def initialize(self, broker_host: str = "localhost"):
        """Initialize dashboard with MQTT connection"""
        
        # In real system, this connects to your RunPod MQTT broker
        print(f"🔌 Initializing intelligent dashboard for user {self.user_id}")
        print(f"📡 MQTT Broker: {broker_host}")
        
        # Initialize MQTT client (simulated for demo)
        self.dashboard_mqtt = LocalDashboardMQTT(self.user_id, broker_host)
        
        # Add DNA-aware event handlers
        self.setup_intelligent_handlers()
        
        print("✅ Intelligent dashboard ready!")
    
    def setup_intelligent_handlers(self):
        """Setup MQTT handlers that use DNA intelligence"""
        
        # Handler for scraping results that updates DNA
        async def on_scraping_complete(data):
            domain = data.get('domain')
            if domain:
                await self.orchestrator.dna_manager.update_website_dna(domain, data)
                print(f"🧬 Updated DNA for {domain} based on scraping results")
        
        # Handler for DNA queries from other components
        async def on_dna_request(data):
            domain = data.get('domain')
            if domain:
                intelligence = await self.orchestrator.get_domain_intelligence(domain)
                print(f"📊 Provided DNA intelligence for {domain}")
                return intelligence
        
        # Store handlers (in real MQTT system, these would be registered)
        self.dna_handlers = {
            'scraping_complete': on_scraping_complete,
            'dna_request': on_dna_request
        }
    
    async def handle_user_request(self, user_input: str) -> dict:
        """
        Main handler for user requests - with DNA intelligence
        This is the core of your dashboard functionality
        """
        
        print(f"\n👤 User Request: '{user_input}'")
        
        # Step 1: Use DNA intelligence to process request
        result = await self.orchestrator.process_user_request(user_input, self.user_id)
        
        # Step 2: Format response for dashboard UI
        if result.get('source') == 'cache':
            # Cached data response
            dashboard_response = {
                'type': 'cached_data',
                'status': 'instant',
                'data': result['data'],
                'meta': {
                    'source': 'cache',
                    'cached_at': result['cached_at'].isoformat(),
                    'reason': 'Data is fresh enough',
                    'response_time_ms': 50
                }
            }
            
            print(f"⚡ INSTANT RESPONSE: Served from cache")
            
        else:
            # New scraping required
            strategy = result['strategy']
            dashboard_response = {
                'type': 'scraping_initiated',
                'status': 'processing',
                'task_id': result['task_id'],
                'strategy': {
                    'type': strategy['strategy_type'],
                    'estimated_time': strategy['estimated_time_seconds'],
                    'reason': strategy['reason'],
                    'stealth_level': strategy['stealth_level']
                },
                'meta': {
                    'estimated_completion': result['estimated_completion'].isoformat()
                }
            }
            
            print(f"🚀 SCRAPING INITIATED: {strategy['strategy_type']} strategy")
            print(f"   Reason: {strategy['reason']}")
            print(f"   Estimated time: {strategy['estimated_time_seconds']}s")
            
            # In real system: send MQTT message to scraper VMs
            await self.simulate_mqtt_to_scraper(result)
        
        return dashboard_response
    
    async def simulate_mqtt_to_scraper(self, scraping_result):
        """Simulate sending intelligent scraping request via MQTT"""
        
        task_id = scraping_result['task_id']
        strategy = scraping_result['strategy']
        
        # This would be an actual MQTT publish in real system
        mqtt_message = {
            'task_id': task_id,
            'user_id': self.user_id,
            'strategy': strategy,
            'dna_context': True,
            'timestamp': datetime.now().isoformat()
        }
        
        print(f"📡 MQTT → Scraper: {json.dumps(mqtt_message, indent=2)}")
        
        # Simulate scraper receiving and using DNA intelligence
        await asyncio.sleep(1)
        print(f"🤖 Scraper VM: Received intelligent task with DNA context")
        print(f"   Using {strategy['stealth_level']} stealth level")
        print(f"   Known selectors: {len(strategy.get('known_selectors', {}))} available")
    
    async def get_domain_summary(self, domain: str) -> dict:
        """Get DNA summary for dashboard display"""
        
        intelligence = await self.orchestrator.get_domain_intelligence(domain)
        
        if 'error' in intelligence:
            return {
                'domain': domain,
                'status': 'unknown',
                'message': 'No scraping history available'
            }
        
        # Format for dashboard UI
        summary = {
            'domain': domain,
            'status': 'known',
            'metrics': {
                'success_rate': f"{intelligence['success_rate_7d']:.1%}",
                'avg_response_time': f"{intelligence['avg_load_time_ms']/1000:.1f}s",
                'reliability': 'High' if intelligence['success_rate_7d'] > 0.8 else 'Medium',
                'last_scraped': intelligence.get('dna_created', datetime.now()).strftime('%Y-%m-%d %H:%M')
            },
            'intelligence': {
                'layout_changes': intelligence['layout_changes'],
                'stealth_required': intelligence['stealth_level'],
                'selectors_learned': intelligence['selector_stability'],
                'recommended_frequency': f"{intelligence['recommended_frequency_hours']}h"
            }
        }
        
        return summary

async def demo_complete_integration():
    """Demonstrate complete dashboard + DNA integration"""
    
    print("🎯 COMPLETE INTELLIGENT DASHBOARD DEMO")
    print("=" * 50)
    print("This shows how your local dashboard app would work with DNA intelligence")
    
    # Initialize intelligent dashboard
    dashboard = IntelligentDashboardIntegration("user_123")
    await dashboard.initialize("your-runpod-ip")
    
    # Test user requests
    test_requests = [
        "Get iPhone 15 prices from Amazon",
        "Find gaming laptops on Best Buy", 
        "Show me Amazon iPhone prices again",  # Should use cache
        "Check Best Buy laptop inventory"       # Should use learned strategy
    ]
    
    print(f"\n🎮 SIMULATING USER INTERACTIONS:")
    
    for i, request in enumerate(test_requests, 1):
        print(f"\n{'='*60}")
        print(f"🎯 REQUEST {i}")
        
        # Process user request with DNA intelligence
        response = await dashboard.handle_user_request(request)
        
        # Show dashboard response
        print(f"\n📱 DASHBOARD RESPONSE:")
        if response['type'] == 'cached_data':
            print(f"   ⚡ Type: Instant (cached)")
            print(f"   📊 Data: {len(response['data'])} items")
            print(f"   🕐 Response Time: {response['meta']['response_time_ms']}ms")
        else:
            print(f"   🚀 Type: Processing (scraping)")
            print(f"   ⏱️ Estimated Time: {response['strategy']['estimated_time']}s")
            print(f"   🛡️ Strategy: {response['strategy']['type']}")
            print(f"   💡 Reason: {response['strategy']['reason']}")
        
        # Simulate some time passing
        await asyncio.sleep(2)
    
    # Show domain intelligence dashboard
    print(f"\n{'='*60}")
    print(f"📊 DOMAIN INTELLIGENCE DASHBOARD")
    
    domains = ['amazon.com', 'bestbuy.com']
    for domain in domains:
        summary = await dashboard.get_domain_summary(domain)
        
        print(f"\n🌐 {domain.upper()}:")
        if summary['status'] == 'known':
            metrics = summary['metrics']
            intel = summary['intelligence']
            
            print(f"   📈 Success Rate: {metrics['success_rate']}")
            print(f"   ⚡ Avg Response: {metrics['avg_response_time']}")
            print(f"   🔒 Reliability: {metrics['reliability']}")
            print(f"   🕐 Last Scraped: {metrics['last_scraped']}")
            print(f"   🧬 DNA Quality: {intel['selectors_learned']} selectors learned")
            print(f"   🛡️ Stealth Level: {intel['stealth_required']}")
            print(f"   📊 Recommended Freq: {intel['recommended_frequency']}")
        else:
            print(f"   ❓ Status: {summary['message']}")
    
    print(f"\n🎉 DEMO COMPLETE!")
    print("This demonstrates the complete intelligent scraping ecosystem:")
    print("✅ Local dashboard with AI natural language processing")
    print("✅ DNA intelligence for optimal scraping strategies") 
    print("✅ MQTT communication with cloud infrastructure")
    print("✅ Real-time learning and adaptation")
    print("✅ Cost optimization through intelligent caching")

if __name__ == "__main__":
    asyncio.run(demo_complete_integration())