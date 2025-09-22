#!/usr/bin/env python3
"""
Website DNA Intelligence System
Complete implementation of intelligent scraping with website DNA + freshness strategy
"""

import asyncio
import json
import time
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, asdict
from urllib.parse import urlparse
import hashlib

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@dataclass
class WebsiteDNA:
    """Website DNA data structure"""
    domain: str
    last_scraped: datetime
    scrape_frequency_hours: int = 24
    
    # Structure DNA
    page_structure: Dict = None
    selector_stability: Dict = None
    layout_changes_detected: int = 0
    
    # Performance DNA
    avg_load_time_ms: int = 3000
    success_rate: float = 0.0
    error_patterns: Dict = None
    
    # Anti-bot DNA
    captcha_frequency: float = 0.0
    rate_limit_threshold: int = 100
    stealth_requirements: Dict = None
    
    # Content DNA
    content_update_patterns: Dict = None
    data_freshness_hours: int = 24
    
    def __post_init__(self):
        if self.page_structure is None:
            self.page_structure = {}
        if self.selector_stability is None:
            self.selector_stability = {}
        if self.error_patterns is None:
            self.error_patterns = {}
        if self.stealth_requirements is None:
            self.stealth_requirements = {'level': 'medium'}
        if self.content_update_patterns is None:
            self.content_update_patterns = {}

@dataclass
class ScrapingStrategy:
    """Intelligent scraping strategy based on DNA"""
    domain: str
    strategy_type: str  # 'use_cache', 'discovery', 'normal', 'careful'
    stealth_level: str  # 'low', 'medium', 'high', 'maximum'
    delay_ms: int = 1500
    timeout_seconds: int = 30
    retry_attempts: int = 2
    use_proxy: bool = False
    known_selectors: Dict = None
    estimated_time_seconds: int = 30
    reason: str = ""
    
    def __post_init__(self):
        if self.known_selectors is None:
            self.known_selectors = {}

class WebsiteDNAManager:
    """Manages website DNA intelligence and learning"""
    
    def __init__(self):
        # In-memory storage (replace with actual database)
        self.dna_storage: Dict[str, WebsiteDNA] = {}
        self.scraping_history: List[Dict] = []
        self.selector_evolution: List[Dict] = []
        
    async def get_website_dna(self, domain: str) -> Optional[WebsiteDNA]:
        """Retrieve website DNA for a domain"""
        return self.dna_storage.get(domain)
    
    async def update_website_dna(self, domain: str, scraping_result: Dict):
        """Update website DNA based on scraping results"""
        
        current_dna = self.dna_storage.get(domain)
        
        if not current_dna:
            # Create new DNA
            current_dna = WebsiteDNA(
                domain=domain,
                last_scraped=datetime.now(),
                page_structure=scraping_result.get('selectors_used', {}),
                avg_load_time_ms=scraping_result.get('load_time_ms', 3000),
                success_rate=1.0 if scraping_result.get('success') else 0.0
            )
        else:
            # Update existing DNA
            current_dna.last_scraped = datetime.now()
            
            # Update success rate (weighted average)
            old_weight = 0.7
            new_weight = 0.3
            new_success = 1.0 if scraping_result.get('success') else 0.0
            current_dna.success_rate = (old_weight * current_dna.success_rate + 
                                      new_weight * new_success)
            
            # Update load time (weighted average)
            if 'load_time_ms' in scraping_result:
                current_dna.avg_load_time_ms = int(
                    old_weight * current_dna.avg_load_time_ms + 
                    new_weight * scraping_result['load_time_ms']
                )
            
            # Detect selector changes
            used_selectors = scraping_result.get('selectors_used', {})
            if used_selectors != current_dna.page_structure:
                current_dna.layout_changes_detected += 1
                await self.track_selector_evolution(domain, 
                                                  current_dna.page_structure,
                                                  used_selectors)
                current_dna.page_structure = used_selectors
            
            # Update stealth requirements based on errors
            errors = scraping_result.get('errors', [])
            if any('captcha' in str(error).lower() for error in errors):
                current_dna.captcha_frequency += 0.1
                current_dna.stealth_requirements['level'] = 'high'
            
            if any('rate limit' in str(error).lower() for error in errors):
                current_dna.rate_limit_threshold = max(50, current_dna.rate_limit_threshold - 10)
        
        # Store updated DNA
        self.dna_storage[domain] = current_dna
        
        # Add to scraping history
        self.scraping_history.append({
            'domain': domain,
            'timestamp': datetime.now(),
            'success': scraping_result.get('success', False),
            'load_time_ms': scraping_result.get('load_time_ms', 0),
            'selectors_used': scraping_result.get('selectors_used', {}),
            'errors': scraping_result.get('errors', [])
        })
        
        logger.info(f"Updated DNA for {domain} - Success rate: {current_dna.success_rate:.2f}")
    
    async def track_selector_evolution(self, domain: str, old_selectors: Dict, new_selectors: Dict):
        """Track how selectors evolve over time"""
        
        for selector_type, old_selector in old_selectors.items():
            new_selector = new_selectors.get(selector_type)
            if new_selector and new_selector != old_selector:
                evolution_record = {
                    'domain': domain,
                    'selector_type': selector_type,
                    'old_selector': old_selector,
                    'new_selector': new_selector,
                    'confidence_score': 0.8,  # Calculate based on success
                    'detected_at': datetime.now()
                }
                self.selector_evolution.append(evolution_record)
                logger.info(f"Selector evolution detected for {domain}: {selector_type}")
    
    async def generate_scraping_strategy(self, domain: str, user_intent: str) -> ScrapingStrategy:
        """Generate intelligent scraping strategy based on DNA"""
        
        dna = await self.get_website_dna(domain)
        
        if not dna:
            return ScrapingStrategy(
                domain=domain,
                strategy_type='discovery',
                stealth_level='high',
                delay_ms=2000,
                reason='First time scraping this domain - discovery mode'
            )
        
        # Calculate data freshness
        hours_since_scraped = (datetime.now() - dna.last_scraped).total_seconds() / 3600
        
        # Check if cached data is fresh enough
        if hours_since_scraped < dna.data_freshness_hours:
            return ScrapingStrategy(
                domain=domain,
                strategy_type='use_cache',
                stealth_level='none',
                delay_ms=0,
                estimated_time_seconds=1,
                reason=f'Data is fresh (scraped {hours_since_scraped:.1f}h ago)'
            )
        
        # Determine strategy based on success rate and patterns
        if dna.success_rate < 0.5:  # 50% success rate
            return ScrapingStrategy(
                domain=domain,
                strategy_type='careful',
                stealth_level='maximum',
                delay_ms=5000,
                retry_attempts=3,
                use_proxy=True,
                timeout_seconds=60,
                estimated_time_seconds=120,
                reason=f'Low success rate ({dna.success_rate:.1f}%) - using careful approach'
            )
        
        elif dna.captcha_frequency > 0.3:  # High captcha frequency
            return ScrapingStrategy(
                domain=domain,
                strategy_type='careful',
                stealth_level='maximum',
                delay_ms=8000,
                retry_attempts=2,
                use_proxy=True,
                estimated_time_seconds=90,
                reason=f'High captcha frequency ({dna.captcha_frequency:.1f}) - maximum stealth'
            )
        
        elif dna.layout_changes_detected > 3:  # Frequent layout changes
            return ScrapingStrategy(
                domain=domain,
                strategy_type='adaptive',
                stealth_level='high',
                delay_ms=3000,
                known_selectors=dna.page_structure,
                estimated_time_seconds=dna.avg_load_time_ms // 1000 + 20,
                reason=f'Frequent layout changes ({dna.layout_changes_detected}) - adaptive mode'
            )
        
        else:  # Normal strategy
            return ScrapingStrategy(
                domain=domain,
                strategy_type='normal',
                stealth_level='medium',
                delay_ms=1500,
                known_selectors=dna.page_structure,
                estimated_time_seconds=dna.avg_load_time_ms // 1000 + 10,
                reason='Standard approach based on stable DNA'
            )
    
    async def get_domain_analytics(self, domain: str) -> Dict:
        """Get analytics for a specific domain"""
        
        dna = await self.get_website_dna(domain)
        if not dna:
            return {'error': 'No DNA data available'}
        
        # Get recent scraping history
        recent_history = [
            record for record in self.scraping_history
            if record['domain'] == domain and 
            record['timestamp'] > datetime.now() - timedelta(days=7)
        ]
        
        # Calculate analytics
        total_scrapes = len(recent_history)
        successful_scrapes = sum(1 for record in recent_history if record['success'])
        avg_load_time = sum(record['load_time_ms'] for record in recent_history) / max(1, total_scrapes)
        
        return {
            'domain': domain,
            'dna_created': dna.last_scraped,
            'total_scrapes_7d': total_scrapes,
            'success_rate_7d': successful_scrapes / max(1, total_scrapes),
            'avg_load_time_ms': avg_load_time,
            'layout_changes': dna.layout_changes_detected,
            'captcha_frequency': dna.captcha_frequency,
            'stealth_level': dna.stealth_requirements.get('level', 'medium'),
            'recommended_frequency_hours': dna.scrape_frequency_hours,
            'selector_stability': len(dna.page_structure)
        }

class IntelligentScrapingOrchestrator:
    """Main orchestrator for intelligent scraping with DNA"""
    
    def __init__(self):
        self.dna_manager = WebsiteDNAManager()
        self.active_tasks: Dict[str, Dict] = {}
    
    async def process_user_request(self, user_input: str, user_id: str) -> Dict:
        """Process user request with DNA intelligence"""
        
        # Parse user intent (simplified - in reality, use NLP)
        intent = await self.parse_user_intent(user_input)
        
        logger.info(f"Processing request for {intent['domain']}: {intent['description']}")
        
        # Step 1: Check website DNA
        strategy = await self.dna_manager.generate_scraping_strategy(
            intent['domain'], 
            intent['description']
        )
        
        logger.info(f"Strategy for {intent['domain']}: {strategy.strategy_type} - {strategy.reason}")
        
        # Step 2: Handle based on strategy
        if strategy.strategy_type == 'use_cache':
            return await self.serve_cached_data(intent, strategy)
        else:
            return await self.initiate_scraping(intent, strategy, user_id)
    
    async def parse_user_intent(self, user_input: str) -> Dict:
        """Parse user intent from natural language (simplified)"""
        
        # This is a simplified parser - in reality, use proper NLP
        if 'amazon' in user_input.lower():
            domain = 'amazon.com'
            url = 'https://amazon.com'
        elif 'best buy' in user_input.lower():
            domain = 'bestbuy.com'
            url = 'https://bestbuy.com'
        elif 'ebay' in user_input.lower():
            domain = 'ebay.com'
            url = 'https://ebay.com'
        else:
            # Extract domain from URL if provided
            domain = 'example.com'
            url = 'https://example.com'
        
        return {
            'domain': domain,
            'url': url,
            'description': user_input,
            'selectors': {
                'title': 'h1, .product-title',
                'price': '.price, .cost, .amount',
                'description': '.description, .product-desc'
            }
        }
    
    async def serve_cached_data(self, intent: Dict, strategy: ScrapingStrategy) -> Dict:
        """Serve cached data when it's fresh enough"""
        
        # In reality, query actual database for cached data
        cached_data = {
            'source': 'cache',
            'domain': intent['domain'],
            'data': [
                {'title': 'Sample Product 1', 'price': '$29.99'},
                {'title': 'Sample Product 2', 'price': '$39.99'}
            ],
            'cached_at': datetime.now() - timedelta(hours=2),
            'strategy': asdict(strategy)
        }
        
        logger.info(f"Serving cached data for {intent['domain']}")
        return cached_data
    
    async def initiate_scraping(self, intent: Dict, strategy: ScrapingStrategy, user_id: str) -> Dict:
        """Initiate new scraping with DNA-based strategy"""
        
        task_id = f"task-{int(time.time())}-{hash(intent['url']) % 10000}"
        
        # Create scraping task
        scraping_task = {
            'task_id': task_id,
            'user_id': user_id,
            'intent': intent,
            'strategy': asdict(strategy),
            'status': 'initiated',
            'created_at': datetime.now()
        }
        
        # Store active task
        self.active_tasks[task_id] = scraping_task
        
        # Simulate scraping execution (in reality, send to VM orchestrator)
        asyncio.create_task(self.simulate_scraping_execution(task_id))
        
        logger.info(f"Initiated scraping task {task_id} for {intent['domain']}")
        
        return {
            'task_id': task_id,
            'status': 'initiated',
            'strategy': asdict(strategy),
            'estimated_completion': datetime.now() + timedelta(seconds=strategy.estimated_time_seconds)
        }
    
    async def simulate_scraping_execution(self, task_id: str):
        """Simulate scraping execution and DNA learning"""
        
        task = self.active_tasks[task_id]
        intent = task['intent']
        strategy = ScrapingStrategy(**task['strategy'])
        
        # Simulate execution time
        await asyncio.sleep(strategy.estimated_time_seconds)
        
        # Simulate scraping result
        success = True  # In reality, actual scraping result
        load_time_ms = strategy.delay_ms + 1000
        
        scraping_result = {
            'success': success,
            'load_time_ms': load_time_ms,
            'selectors_used': intent['selectors'],
            'data_extracted': [
                {'title': f'Product from {intent["domain"]} 1', 'price': '$19.99'},
                {'title': f'Product from {intent["domain"]} 2', 'price': '$29.99'}
            ],
            'errors': [] if success else ['Sample error'],
            'timestamp': datetime.now()
        }
        
        # Update DNA with learning
        await self.dna_manager.update_website_dna(intent['domain'], scraping_result)
        
        # Update task status
        task['status'] = 'completed' if success else 'failed'
        task['result'] = scraping_result
        task['completed_at'] = datetime.now()
        
        logger.info(f"Completed scraping task {task_id} - Success: {success}")
    
    async def get_task_status(self, task_id: str) -> Dict:
        """Get status of a scraping task"""
        return self.active_tasks.get(task_id, {'error': 'Task not found'})
    
    async def get_domain_intelligence(self, domain: str) -> Dict:
        """Get complete intelligence report for a domain"""
        return await self.dna_manager.get_domain_analytics(domain)

async def demo_intelligent_scraping():
    """Demonstrate intelligent scraping with DNA learning"""
    
    print("🧬 Intelligent Scraping with Website DNA Demo")
    print("=" * 50)
    
    orchestrator = IntelligentScrapingOrchestrator()
    user_id = "demo_user_123"
    
    # Test requests
    test_requests = [
        "Get iPhone prices from Amazon",
        "Find Nike shoes on Best Buy", 
        "Show me laptops from Amazon",  # Should use cache if recent
        "Get gaming chairs from Amazon"  # Should use cache if recent
    ]
    
    for i, request in enumerate(test_requests, 1):
        print(f"\n🎯 Test {i}: '{request}'")
        
        # Process request
        result = await orchestrator.process_user_request(request, user_id)
        
        # Show result
        print(f"   Result: {result.get('source', 'scraping')} - Task: {result.get('task_id', 'N/A')}")
        
        if 'strategy' in result:
            strategy = result['strategy']
            print(f"   Strategy: {strategy['strategy_type']} ({strategy['reason']})")
            print(f"   Estimated time: {strategy['estimated_time_seconds']}s")
        
        # Wait for completion if scraping
        if result.get('task_id'):
            await asyncio.sleep(2)  # Wait a bit
            task_status = await orchestrator.get_task_status(result['task_id'])
            print(f"   Status: {task_status.get('status', 'unknown')}")
        
        print(f"   {'='*40}")
    
    # Show domain intelligence
    print(f"\n📊 Domain Intelligence:")
    for domain in ['amazon.com', 'bestbuy.com']:
        intelligence = await orchestrator.get_domain_intelligence(domain)
        if 'error' not in intelligence:
            print(f"\n{domain}:")
            print(f"   Success Rate: {intelligence['success_rate_7d']:.1%}")
            print(f"   Avg Load Time: {intelligence['avg_load_time_ms']:.0f}ms")
            print(f"   Layout Changes: {intelligence['layout_changes']}")
            print(f"   Stealth Level: {intelligence['stealth_level']}")

if __name__ == "__main__":
    asyncio.run(demo_intelligent_scraping())