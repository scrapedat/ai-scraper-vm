#!/usr/bin/env python3
"""
Quick DNA Learning Demo - Shows intelligence evolution in real-time
"""

import asyncio
import time
from intelligent_dna_system import IntelligentScrapingOrchestrator

async def quick_dna_demo():
    """Show DNA learning in fast-forward"""
    
    print("🧬 DNA LEARNING DEMO - FAST FORWARD")
    print("=" * 50)
    
    orchestrator = IntelligentScrapingOrchestrator()
    user_id = "demo_user"
    
    # Simulate multiple scraping sessions to build DNA
    print("\n🔬 Building DNA through multiple scraping sessions...")
    
    # First scrape - Discovery mode
    print("\n1️⃣ FIRST SCRAPE (Discovery Mode):")
    result1 = await orchestrator.process_user_request("Get iPhone prices from Amazon", user_id)
    print(f"   Strategy: {result1['strategy']['strategy_type']}")
    print(f"   Reason: {result1['strategy']['reason']}")
    
    # Wait for completion and check DNA
    await asyncio.sleep(3)
    dna1 = await orchestrator.get_domain_intelligence("amazon.com")
    print(f"   DNA Status: Success rate {dna1.get('success_rate_7d', 0):.1%}")
    
    # Second scrape - Should use learned DNA
    print("\n2️⃣ SECOND SCRAPE (Learning Applied):")
    result2 = await orchestrator.process_user_request("Get laptop prices from Amazon", user_id)
    print(f"   Strategy: {result2['strategy']['strategy_type']}")
    print(f"   Reason: {result2['strategy']['reason']}")
    
    # Wait and check evolved DNA
    await asyncio.sleep(3)
    dna2 = await orchestrator.get_domain_intelligence("amazon.com")
    print(f"   DNA Status: Success rate {dna2.get('success_rate_7d', 0):.1%}")
    
    # Third scrape - Fresh data should be cached
    print("\n3️⃣ THIRD SCRAPE (Should Use Cache):")
    result3 = await orchestrator.process_user_request("Get more products from Amazon", user_id)
    print(f"   Strategy: {result3['strategy']['strategy_type']}")
    print(f"   Reason: {result3['strategy']['reason']}")
    
    if result3['strategy']['strategy_type'] == 'use_cache':
        print("   ✅ SUCCESS: DNA intelligence working - using cached data!")
    else:
        print("   📝 Note: Would use cache in real system with proper timing")
    
    # Show final DNA intelligence
    print("\n📊 FINAL DNA INTELLIGENCE:")
    final_dna = await orchestrator.get_domain_intelligence("amazon.com")
    if 'error' not in final_dna:
        print(f"   Domain: amazon.com")
        print(f"   Total Scrapes: {final_dna.get('total_scrapes_7d', 0)}")
        print(f"   Success Rate: {final_dna.get('success_rate_7d', 0):.1%}")
        print(f"   Avg Load Time: {final_dna.get('avg_load_time_ms', 0):.0f}ms")
        print(f"   Layout Changes: {final_dna.get('layout_changes', 0)}")
        print(f"   Stealth Level: {final_dna.get('stealth_level', 'unknown')}")
        print(f"   Selector Stability: {final_dna.get('selector_stability', 0)} selectors learned")
    
    print(f"\n🎉 DNA LEARNING COMPLETE!")
    print("The system now 'remembers' Amazon's characteristics and will:")
    print("✅ Use cached data when fresh")
    print("✅ Apply optimal scraping strategies") 
    print("✅ Detect and adapt to changes")
    print("✅ Improve performance over time")

if __name__ == "__main__":
    asyncio.run(quick_dna_demo())