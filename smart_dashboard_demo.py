#!/usr/bin/env python3
"""
Complete Dashboard + DNA Integration Example (Simplified)
Shows the intelligent scraping system your dashboard would implement
"""

import asyncio
import json
from datetime import datetime
from intelligent_dna_system import IntelligentScrapingOrchestrator

class SmartDashboard:
    """
    Your Local Dashboard Application with DNA Intelligence
    This demonstrates the complete user experience
    """
    
    def __init__(self, user_id: str):
        self.user_id = user_id
        self.orchestrator = IntelligentScrapingOrchestrator()
        
    async def process_user_command(self, user_input: str):
        """Main entry point - what users interact with"""
        
        print(f"\n💬 User: '{user_input}'")
        print("🤔 Dashboard: Let me check what I know about this request...")
        
        # Use DNA intelligence to process request
        result = await self.orchestrator.process_user_request(user_input, self.user_id)
        
        if result.get('source') == 'cache':
            # Instant response from cache
            print("⚡ Dashboard: I have fresh data cached!")
            print(f"📊 Showing {len(result['data'])} results from cache")
            print(f"🕐 Data age: {(datetime.now() - result['cached_at']).total_seconds()/3600:.1f} hours")
            return result
        
        else:
            # Need to scrape
            strategy = result['strategy']
            print(f"🚀 Dashboard: Starting intelligent scraping...")
            print(f"🧬 Strategy: {strategy['strategy_type']} ({strategy['reason']})")
            print(f"⏱️ Estimated time: {strategy['estimated_time_seconds']} seconds")
            print(f"🛡️ Stealth level: {strategy['stealth_level']}")
            
            # In real system: send to scraper VMs via MQTT
            print("📡 Sending request to AI Scraper VMs...")
            
            return result
    
    async def show_website_intelligence(self, domain: str):
        """Show what the system has learned about a website"""
        
        intelligence = await self.orchestrator.get_domain_intelligence(domain)
        
        print(f"\n🧬 WEBSITE DNA: {domain}")
        print("=" * 40)
        
        if 'error' in intelligence:
            print("❓ No intelligence available - never scraped before")
            return
        
        print(f"📊 Success Rate: {intelligence['success_rate_7d']:.1%}")
        print(f"⚡ Avg Load Time: {intelligence['avg_load_time_ms']/1000:.1f}s")
        print(f"🛡️ Stealth Level: {intelligence['stealth_level']}")
        print(f"🔄 Layout Changes: {intelligence['layout_changes']}")
        print(f"🎯 Selectors Learned: {intelligence['selector_stability']}")
        print(f"📅 Recommended Frequency: {intelligence['recommended_frequency_hours']}h")
        
        # Intelligence level assessment
        total_scrapes = intelligence['total_scrapes_7d']
        if total_scrapes == 0:
            level = "🌱 New"
        elif total_scrapes < 5:
            level = "🔍 Learning"
        elif total_scrapes < 20:
            level = "🧠 Smart"
        else:
            level = "🎓 Expert"
        
        print(f"🎯 Intelligence Level: {level} ({total_scrapes} scrapes)")

async def demo_user_experience():
    """Demonstrate the complete user experience"""
    
    print("🎯 SMART DASHBOARD - USER EXPERIENCE DEMO")
    print("=" * 50)
    print("This shows how your local dashboard app provides intelligent scraping")
    
    dashboard = SmartDashboard("user_123")
    
    # Simulate user session
    print("\n🎮 USER SESSION SIMULATION:")
    
    # Request 1: First time scraping Amazon
    await dashboard.process_user_command("Get iPhone 15 prices from Amazon")
    await asyncio.sleep(2)  # Wait for "scraping"
    
    # Show what was learned
    await dashboard.show_website_intelligence("amazon.com")
    
    print("\n" + "="*60)
    
    # Request 2: Scraping Best Buy
    await dashboard.process_user_command("Find gaming laptops under $1000 on Best Buy")
    await asyncio.sleep(2)
    
    await dashboard.show_website_intelligence("bestbuy.com")
    
    print("\n" + "="*60)
    
    # Request 3: Amazon again - should be smarter now
    await dashboard.process_user_command("Show me more iPhone accessories from Amazon")
    
    print("\n" + "="*60)
    
    # Request 4: Fresh Amazon request - might use cache
    await dashboard.process_user_command("Get Apple Watch prices from Amazon")
    
    print("\n📊 FINAL INTELLIGENCE SUMMARY:")
    print("=" * 40)
    
    domains = ["amazon.com", "bestbuy.com"]
    for domain in domains:
        await dashboard.show_website_intelligence(domain)
        print()
    
    print("🎉 SESSION COMPLETE!")
    print("\nWhat happened:")
    print("✅ First requests used discovery mode")
    print("✅ System learned optimal strategies for each site")
    print("✅ Subsequent requests used learned intelligence")
    print("✅ Fresh data served from cache when available")
    print("✅ Each scrape made the system smarter")

async def demo_business_scenarios():
    """Show real business use cases"""
    
    print("\n💼 BUSINESS SCENARIOS DEMO")
    print("=" * 50)
    
    dashboard = SmartDashboard("business_user")
    
    scenarios = [
        {
            'user': 'E-commerce Manager',
            'request': 'Track competitor prices on Amazon for our top 10 products daily',
            'value': 'Automated competitive intelligence with cost optimization'
        },
        {
            'user': 'Market Researcher', 
            'request': 'Monitor product reviews and ratings across Best Buy and Amazon',
            'value': 'Real-time market sentiment with intelligent caching'
        },
        {
            'user': 'Inventory Manager',
            'request': 'Check stock levels for electronics on major retailers weekly',
            'value': 'Supply chain intelligence with optimal scraping frequency'
        }
    ]
    
    for i, scenario in enumerate(scenarios, 1):
        print(f"\n📋 SCENARIO {i}: {scenario['user']}")
        print(f"Request: '{scenario['request']}'")
        
        result = await dashboard.process_user_command(scenario['request'])
        
        print(f"💰 Business Value: {scenario['value']}")
        
        if result.get('strategy'):
            strategy = result['strategy']
            print(f"🎯 Intelligence Applied: {strategy['strategy_type']}")
            print(f"💡 Why: {strategy['reason']}")
    
    print(f"\n🚀 BUSINESS BENEFITS:")
    print("💰 Cost Reduction: Smart caching reduces unnecessary scraping")
    print("⚡ Speed: Instant results for fresh data")
    print("🛡️ Reliability: Adaptive strategies prevent blocking")
    print("📈 Scalability: Learns optimal patterns for each site")
    print("🎯 Intelligence: Gets smarter with every use")

if __name__ == "__main__":
    print("Running User Experience Demo...")
    asyncio.run(demo_user_experience())
    
    print("\n" + "="*80 + "\n")
    
    print("Running Business Scenarios Demo...")
    asyncio.run(demo_business_scenarios())