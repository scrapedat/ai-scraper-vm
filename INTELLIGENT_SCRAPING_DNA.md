# 🧬 Intelligent Scraping with Website DNA + Freshness Strategy

## 🎯 **Smart Dashboard → DB → Scraper Flow**

Your approach is **exactly right**! The dashboard should consult the database first to understand:
- **Website DNA**: Structure, selectors, change patterns
- **Data Freshness**: When was it last scraped
- **Scraping Strategy**: Optimal approach based on history

## 🔄 **Complete Intelligence Flow**

```
User Request: "Get iPhone prices from Best Buy"
    ↓
1. Dashboard → DB: Check website DNA & freshness
    ↓
2. DB Response: "bestbuy.com last scraped 46 hours ago, 
                 DNA shows price selector changed,
                 success rate 94%, avg load time 3.2s"
    ↓
3. Dashboard → Scraper: Smart request with context
    ↓
4. Scraper: Uses DB intelligence for optimal strategy
    ↓
5. Results → DB: Updates DNA + freshness data
    ↓
6. Dashboard: Shows results with context
```

## 🧬 **Website DNA Data Structure**

### Database Schema for Website Intelligence
```sql
-- Website DNA table
CREATE TABLE website_dna (
    id SERIAL PRIMARY KEY,
    domain VARCHAR(255) UNIQUE NOT NULL,
    last_scraped TIMESTAMP,
    scrape_frequency_hours INTEGER DEFAULT 24,
    
    -- Structure DNA
    page_structure JSONB,
    selector_stability JSONB,
    layout_changes_detected INTEGER DEFAULT 0,
    
    -- Performance DNA
    avg_load_time_ms INTEGER,
    success_rate DECIMAL(5,2),
    error_patterns JSONB,
    
    -- Anti-bot DNA
    captcha_frequency DECIMAL(5,2),
    rate_limit_threshold INTEGER,
    stealth_requirements JSONB,
    
    -- Content DNA
    content_update_patterns JSONB,
    data_freshness_hours INTEGER,
    
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

-- Scraping history for learning
CREATE TABLE scraping_sessions (
    id SERIAL PRIMARY KEY,
    domain VARCHAR(255),
    url TEXT,
    selectors_used JSONB,
    success BOOLEAN,
    error_type VARCHAR(100),
    load_time_ms INTEGER,
    data_extracted JSONB,
    timestamp TIMESTAMP DEFAULT NOW()
);

-- Selector evolution tracking
CREATE TABLE selector_evolution (
    id SERIAL PRIMARY KEY,
    domain VARCHAR(255),
    selector_type VARCHAR(100), -- 'price', 'title', 'description'
    old_selector TEXT,
    new_selector TEXT,
    confidence_score DECIMAL(5,2),
    detected_at TIMESTAMP DEFAULT NOW()
);
```

## 🚀 **Enhanced MQTT Communication Flow**

### 1. Dashboard Checks Website DNA First
```python
class IntelligentDashboard:
    
    async def handle_user_request(self, user_input: str):
        """
        Process user request with website intelligence
        """
        # Parse user intent
        intent = self.parse_user_intent(user_input)
        # "Get iPhone prices from Best Buy"
        
        # Step 1: Consult database for website DNA
        website_dna = await self.query_website_dna(intent.domain)
        
        if website_dna:
            freshness_hours = (datetime.now() - website_dna['last_scraped']).total_seconds() / 3600
            
            # Check if data is fresh enough
            if freshness_hours < website_dna['scrape_frequency_hours']:
                # Return cached data
                return await self.get_cached_data(intent)
            
            # Prepare intelligent scraping request
            scraping_request = {
                'task_id': f"task-{int(time.time())}",
                'url': intent.url,
                'intent': intent.description,
                
                # Include website DNA context
                'website_dna': {
                    'domain': intent.domain,
                    'last_scraped_hours_ago': freshness_hours,
                    'known_selectors': website_dna['page_structure'],
                    'success_rate': website_dna['success_rate'],
                    'avg_load_time': website_dna['avg_load_time_ms'],
                    'stealth_level': website_dna['stealth_requirements'],
                    'rate_limits': website_dna['rate_limit_threshold'],
                    'selector_changes': website_dna['layout_changes_detected']
                },
                
                # Freshness strategy
                'freshness_strategy': {
                    'data_age_hours': freshness_hours,
                    'force_refresh': freshness_hours > 48,
                    'compare_with_cache': True,
                    'update_dna': True
                }
            }
            
        else:
            # First time scraping this domain
            scraping_request = {
                'task_id': f"task-{int(time.time())}",
                'url': intent.url,
                'intent': intent.description,
                'website_dna': None,  # Will be discovered
                'discovery_mode': True
            }
        
        # Send to scraper with intelligence
        return await self.send_intelligent_scraping_request(scraping_request)
    
    async def query_website_dna(self, domain: str):
        """Query database for website DNA"""
        
        query_message = {
            'query_id': f"dna-{int(time.time())}",
            'query_type': 'website_dna',
            'domain': domain,
            'fields': [
                'last_scraped', 'scrape_frequency_hours', 
                'page_structure', 'success_rate',
                'stealth_requirements', 'rate_limit_threshold'
            ]
        }
        
        # MQTT: Dashboard → DB
        await self.mqtt_publish(
            f"dashboard/{self.user_id}/db/website_dna_query",
            query_message
        )
        
        # Wait for response
        return await self.wait_for_db_response(query_message['query_id'])
```

### 2. Database Responds with Website DNA
```python
class WebsiteDNAManager:
    
    async def handle_dna_query(self, query):
        """Return website DNA and freshness data"""
        
        domain = query['domain']
        
        # Get website DNA
        dna_data = await self.db.execute("""
            SELECT 
                domain, last_scraped, scrape_frequency_hours,
                page_structure, selector_stability,
                avg_load_time_ms, success_rate,
                stealth_requirements, rate_limit_threshold,
                content_update_patterns, data_freshness_hours
            FROM website_dna 
            WHERE domain = %s
        """, [domain])
        
        # Get recent scraping performance
        recent_performance = await self.db.execute("""
            SELECT 
                AVG(load_time_ms) as avg_load,
                COUNT(*) FILTER (WHERE success = true) * 100.0 / COUNT(*) as success_rate,
                COUNT(*) as total_attempts
            FROM scraping_sessions 
            WHERE domain = %s 
            AND timestamp > NOW() - INTERVAL '7 days'
        """, [domain])
        
        # Check for recent selector changes
        selector_changes = await self.db.execute("""
            SELECT selector_type, new_selector, confidence_score, detected_at
            FROM selector_evolution 
            WHERE domain = %s 
            AND detected_at > NOW() - INTERVAL '30 days'
            ORDER BY detected_at DESC
        """, [domain])
        
        response = {
            'query_id': query['query_id'],
            'domain': domain,
            'dna_found': bool(dna_data),
            'website_dna': dna_data[0] if dna_data else None,
            'recent_performance': recent_performance[0] if recent_performance else None,
            'recent_selector_changes': selector_changes,
            'recommendation': self.generate_scraping_recommendation(
                dna_data[0] if dna_data else None,
                recent_performance[0] if recent_performance else None
            )
        }
        
        # MQTT: DB → Dashboard
        await self.mqtt_publish(
            f"db/{self.user_id}/website_dna_response",
            response
        )
    
    def generate_scraping_recommendation(self, dna, performance):
        """Generate intelligent scraping strategy"""
        
        if not dna:
            return {
                'strategy': 'discovery',
                'stealth_level': 'high',
                'delay_ms': 2000,
                'reason': 'First time scraping this domain'
            }
        
        # Calculate freshness
        hours_since_scraped = (datetime.now() - dna['last_scraped']).total_seconds() / 3600
        
        if hours_since_scraped < dna['data_freshness_hours']:
            return {
                'strategy': 'use_cache',
                'cache_valid': True,
                'reason': f'Data is fresh (scraped {hours_since_scraped:.1f}h ago)'
            }
        
        # Determine strategy based on success rate
        if performance and performance['success_rate'] < 70:
            return {
                'strategy': 'careful',
                'stealth_level': 'maximum',
                'delay_ms': 5000,
                'use_proxy': True,
                'reason': f'Low success rate ({performance["success_rate"]:.1f}%)'
            }
        
        return {
            'strategy': 'normal',
            'stealth_level': 'medium',
            'delay_ms': 1500,
            'reason': 'Standard scraping approach'
        }
```

### 3. Scraper Uses DNA Intelligence
```python
class IntelligentScraper:
    
    async def handle_scraping_request(self, request):
        """Execute scraping with website DNA intelligence"""
        
        task_id = request['task_id']
        url = request['url']
        website_dna = request.get('website_dna')
        
        # Configure scraping strategy based on DNA
        if website_dna:
            strategy = await self.configure_with_dna(website_dna)
        else:
            strategy = self.default_discovery_strategy()
        
        # Report strategy to dashboard
        await self.mqtt_publish(
            f"scraper/{self.user_id}/tasks/{task_id}/strategy",
            {
                'task_id': task_id,
                'strategy': strategy,
                'dna_available': bool(website_dna),
                'estimated_time': strategy['estimated_time_seconds']
            }
        )
        
        # Execute scraping
        result = await self.execute_with_strategy(url, strategy)
        
        # Update website DNA based on results
        if result['success']:
            await self.update_website_dna(url, strategy, result)
        
        return result
    
    async def configure_with_dna(self, dna):
        """Configure scraping strategy using website DNA"""
        
        domain = dna['domain']
        last_scraped_hours = dna['last_scraped_hours_ago']
        known_selectors = dna['known_selectors']
        success_rate = dna['success_rate']
        
        strategy = {
            'domain': domain,
            'use_known_selectors': True,
            'selectors': known_selectors,
            'stealth_level': 'medium',
            'delay_ms': 1500,
            'timeout_seconds': 30,
            'retry_attempts': 2
        }
        
        # Adjust based on DNA insights
        if success_rate < 70:
            strategy.update({
                'stealth_level': 'maximum',
                'delay_ms': 5000,
                'use_proxy': True,
                'retry_attempts': 3
            })
        
        if last_scraped_hours > 48:
            strategy.update({
                'force_refresh': True,
                'validate_selectors': True,
                'update_dna': True
            })
        
        if dna.get('selector_changes', 0) > 0:
            strategy.update({
                'adaptive_selectors': True,
                'fallback_discovery': True
            })
        
        # Estimate time based on DNA
        base_time = dna.get('avg_load_time', 3000) / 1000  # Convert to seconds
        strategy['estimated_time_seconds'] = base_time * strategy['retry_attempts'] + 10
        
        return strategy
    
    async def update_website_dna(self, url, strategy, result):
        """Update website DNA with new intelligence"""
        
        from urllib.parse import urlparse
        domain = urlparse(url).netloc
        
        dna_update = {
            'domain': domain,
            'last_scraped': datetime.now().isoformat(),
            'success': result['success'],
            'load_time_ms': result['load_time_ms'],
            'selectors_used': result['selectors_used'],
            'data_quality': result.get('data_quality_score', 0.8),
            'new_selectors_discovered': result.get('discovered_selectors', {}),
            'errors_encountered': result.get('errors', [])
        }
        
        # MQTT: Scraper → DB (DNA update)
        await self.mqtt_publish(
            f"scraper/{self.user_id}/db/dna_update",
            dna_update
        )
```

## 📊 **MQTT Topics for DNA Intelligence**

```bash
# Dashboard → DB: Website DNA queries
dashboard/{user_id}/db/website_dna_query
dashboard/{user_id}/db/freshness_check

# DB → Dashboard: DNA responses
db/{user_id}/dashboard/website_dna_response
db/{user_id}/dashboard/freshness_status

# Dashboard → Scraper: Intelligent requests
dashboard/{user_id}/scraper/intelligent_task

# Scraper → DB: DNA updates
scraper/{user_id}/db/dna_update
scraper/{user_id}/db/selector_evolution

# Scraper → Dashboard: Strategy reports
scraper/{user_id}/dashboard/strategy_report
scraper/{user_id}/dashboard/dna_learning
```

## 🧠 **Intelligence Benefits**

✅ **Avoid Unnecessary Scraping**: Use fresh cached data
✅ **Optimal Strategy**: Configure scraping based on site behavior
✅ **Selector Stability**: Detect and adapt to layout changes
✅ **Performance Optimization**: Use known load times and patterns
✅ **Anti-Bot Evasion**: Apply proven stealth strategies
✅ **Cost Reduction**: Smart caching and frequency management
✅ **Learning System**: Gets smarter with every scrape

## 🎯 **User Experience**

```
User: "Get iPhone prices from Amazon"

Dashboard Intelligence:
- ✅ Amazon last scraped 2 hours ago
- ✅ Data is fresh, using cached results
- ✅ 147 iPhone products found
- ⚡ Response time: 0.3 seconds

vs.

User: "Get iPhone prices from NewStore.com"

Dashboard Intelligence:
- ⚠️ NewStore.com never scraped before
- 🔍 Initiating discovery mode
- 🛡️ Using maximum stealth
- ⏱️ Estimated time: 45 seconds
```

**This is exactly how intelligent scraping should work!** The database becomes the brain that remembers everything about each website, and the scraper becomes adaptive and efficient. 🧬🚀