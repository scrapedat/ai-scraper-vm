"""
Enhanced Website DNA System
Combines structural analysis, performance optimization, and machine learning capabilities
for intelligent web scraping.
"""

import json
import time
import logging
import hashlib
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass, field, asdict
import msgpack
import lzma

logger = logging.getLogger(__name__)

# Framework detection flags
REACT_FLAG = 1 << 0
ANGULAR_FLAG = 1 << 1
VUE_FLAG = 1 << 2
SVELTE_FLAG = 1 << 3
SPA_FLAG = 1 << 4
SSR_FLAG = 1 << 5

@dataclass
class ScrapingStrategy:
    """Represents a specific scraping strategy with its success metrics and configuration"""
    name: str
    strategy_type: str = 'normal'  # 'use_cache', 'discovery', 'normal', 'careful'
    stealth_level: str = 'medium'  # 'low', 'medium', 'high', 'maximum'
    success_rate: float = 0.0
    total_attempts: int = 0
    avg_execution_time: float = 0.0
    last_success: Optional[datetime] = None
    failure_patterns: Dict[str, int] = field(default_factory=dict)
    
    # Strategy configuration
    delay_ms: int = 1500
    timeout_seconds: int = 30
    retry_attempts: int = 2
    use_proxy: bool = False
    known_selectors: Dict = field(default_factory=dict)
    estimated_time_seconds: int = 30
    reason: str = ""  # Explanation for why this strategy was chosen
    
    def update_metrics(self, success: bool, execution_time: float, error: Optional[str] = None):
        """Update strategy metrics after an attempt"""
        self.total_attempts += 1
        if success:
            self.last_success = datetime.now()
            # Update success rate with exponential moving average
            alpha = 0.1  # Weighting factor for recent results
            self.success_rate = (1 - alpha) * self.success_rate + alpha
        elif error:
            self.failure_patterns[error] = self.failure_patterns.get(error, 0) + 1
            
        # Update average execution time
        self.avg_execution_time = (
            (self.avg_execution_time * (self.total_attempts - 1) + execution_time) 
            / self.total_attempts
        )

@dataclass
class WebsiteDNA:
    """Enhanced website DNA structure with versioning and mutation tracking"""
    # Core identification
    domain: str
    version: str = "1.0.0"  # Semantic versioning for DNA snapshots
    timestamp: float = field(default_factory=time.time)
    structure_hash: str = ""
    
    # Evolution tracking
    parent_hash: Optional[str] = None
    mutation_score: float = 0.0
    generation: int = 1
    mutation_history: List[Dict] = field(default_factory=list)
    
    # Technical characteristics
    framework_flags: int = 0
    element_signature: bytes = field(default_factory=bytes)
    accessibility_score: float = 0.0
    performance_hints: Dict[str, Any] = field(default_factory=dict)
    
    # Structure DNA
    page_structure: Dict = field(default_factory=dict)
    selector_stability: Dict[str, float] = field(default_factory=dict)
    layout_changes_detected: int = 0
    
    # Performance DNA
    avg_load_time_ms: int = 3000
    success_rate: float = 0.0
    error_patterns: Dict[str, int] = field(default_factory=dict)
    
    # Anti-bot DNA
    captcha_frequency: float = 0.0
    rate_limit_threshold: int = 100
    stealth_requirements: Dict[str, Any] = field(default_factory=dict)
    
    # Content DNA
    content_update_patterns: Dict = field(default_factory=dict)
    data_freshness_hours: int = 24
    last_scraped: datetime = field(default_factory=datetime.now)
    scrape_frequency_hours: int = 24
    
    # Plan-Execute optimization
    strategies: Dict[str, ScrapingStrategy] = field(default_factory=dict)
    plan_patterns: List[Dict] = field(default_factory=list)
    framework_specific_steps: Dict[str, List[Dict]] = field(default_factory=dict)
    
    def is_fresh(self) -> bool:
        """Check if the data is still fresh based on update patterns"""
        age = (datetime.now() - self.last_scraped).total_seconds() / 3600
        return age < self.scrape_frequency_hours
    
    def get_best_strategy(self) -> Tuple[str, ScrapingStrategy]:
        """Get the most successful strategy for this website"""
        if not self.strategies:
            return None, None
        return max(
            self.strategies.items(), 
            key=lambda x: (x[1].success_rate, -x[1].avg_execution_time)
        )
    
    # Enhanced generate_strategy method with examples from INTELLIGENT_SCRAPING_DNA.md
    def generate_strategy(self, context: Optional[Dict] = None) -> ScrapingStrategy:
        """Generate intelligent scraping strategy based on DNA state
        
        Examples from INTELLIGENT_SCRAPING_DNA.md:
        - 'use_cache': For fresh data (scraped <24h ago)
        - 'discovery': First time scraping (high stealth)
        - 'normal': Stable sites with good success rate
        - 'careful': Low success or high captcha frequency
        """
        if self.is_fresh():
            return ScrapingStrategy(
                name='cache',
                strategy_type='use_cache',
                stealth_level='none',
                delay_ms=0,
                estimated_time_seconds=1,
                reason='Data is fresh (scraped <24h ago)'  # From DNA.md example
            )
        
        # Check success patterns
        if self.success_rate < 0.5:
            return ScrapingStrategy(
                name='careful',
                strategy_type='careful',
                stealth_level='maximum',
                delay_ms=5000,
                retry_attempts=3,
                use_proxy=True,
                timeout_seconds=60,
                estimated_time_seconds=120,
                reason=f'Low success rate ({self.success_rate:.1f}%) - using careful approach'
            )
        
        if self.captcha_frequency > 0.3:
            return ScrapingStrategy(
                name='stealth',
                strategy_type='careful',
                stealth_level='maximum',
                delay_ms=8000,
                retry_attempts=2,
                use_proxy=True,
                estimated_time_seconds=90,
                reason=f'High captcha frequency ({self.captcha_frequency:.1f}) - maximum stealth'
            )
        
        # Additional example from DNA.md: Adaptive for layout changes
        if self.layout_changes_detected > 3:
            return ScrapingStrategy(
                name='adaptive',
                strategy_type='adaptive',
                stealth_level='high',
                delay_ms=3000,
                known_selectors=self.page_structure,
                estimated_time_seconds=self.avg_load_time_ms // 1000 + 20,
                reason=f'Frequent layout changes ({self.layout_changes_detected}) - adaptive mode'  # From DNA.md
            )
        
        # Normal strategy
        return ScrapingStrategy(
            name='normal',
            strategy_type='normal',
            stealth_level='medium',
            delay_ms=1500,
            known_selectors=self.page_structure,
            estimated_time_seconds=self.avg_load_time_ms // 1000 + 10,
            reason='Standard approach based on stable DNA'
        )
    
    def update_structure(self, new_structure: Dict):
        """Update page structure and track changes"""
        if self.page_structure:
            # Calculate similarity score
            old_selectors = set(self.page_structure.keys())
            new_selectors = set(new_structure.keys())
            
            changed = len(old_selectors.symmetric_difference(new_selectors))
            total = len(old_selectors.union(new_selectors))
            
            if total > 0:
                change_ratio = changed / total
                if change_ratio > 0.1:  # More than 10% changed
                    self.layout_changes_detected += 1
                    
                    # Track selector evolution
                    for selector_type, old_selector in self.page_structure.items():
                        new_selector = new_structure.get(selector_type)
                        if new_selector and new_selector != old_selector:
                            if 'selector_evolution' not in self.content_update_patterns:
                                self.content_update_patterns['selector_evolution'] = []
                            
                            self.content_update_patterns['selector_evolution'].append({
                                'selector_type': selector_type,
                                'old_selector': old_selector,
                                'new_selector': new_selector,
                                'confidence_score': self.success_rate,
                                'detected_at': datetime.now().timestamp()
                            })
        
        self.page_structure = new_structure
        self.structure_hash = hashlib.sha256(
            json.dumps(new_structure, sort_keys=True).encode()
        ).hexdigest()
    
    def update_from_result(self, scraping_result: Dict):
        """Update DNA based on scraping results with version tracking"""
        self.last_scraped = datetime.now()
        
        # Update success rate (weighted average)
        old_weight = 0.7
        new_weight = 0.3
        new_success = 1.0 if scraping_result.get('success') else 0.0
        self.success_rate = (old_weight * self.success_rate + new_weight * new_success)
        
        # Update load time (weighted average)
        if 'load_time_ms' in scraping_result:
            self.avg_load_time_ms = int(
                old_weight * self.avg_load_time_ms + 
                new_weight * scraping_result['load_time_ms']
            )
        
        # Update selectors and track changes
        used_selectors = scraping_result.get('selectors_used', {})
        if used_selectors:
            self.update_structure(used_selectors)
        
        # Update anti-bot measures based on errors
        errors = scraping_result.get('errors', [])
        for error in errors:
            error_str = str(error).lower()
            if 'captcha' in error_str:
                self.captcha_frequency += 0.1
                self.stealth_requirements['level'] = 'high'
            elif 'rate limit' in error_str:
                self.rate_limit_threshold = max(50, self.rate_limit_threshold - 10)
                
            # Update error patterns
            self.error_patterns[error_str] = self.error_patterns.get(error_str, 0) + 1
        
        # Update strategy metrics
        strategy_name = scraping_result.get('strategy', 'default')
        if strategy_name in self.strategies:
            strategy = self.strategies[strategy_name]
            strategy.update_metrics(
                success=scraping_result.get('success', False),
                execution_time=scraping_result.get('execution_time', 0.0),
                error=scraping_result.get('error')
            )
        
        # Track changes for version bump
        changes_detected = False
        if 'structure_changed' in scraping_result and scraping_result['structure_changed']:
            changes_detected = True
            self.increment_version('minor')
        elif scraping_result.get('success', False):
            self.increment_version('patch')
        
        # Log diff for version history
        if changes_detected:
            diff = self._calculate_diff(scraping_result)
            self.mutation_history[-1]['diff'] = diff  # Add to latest history entry
    
    def increment_version(self, bump_type: str = 'patch'):
        """Increment DNA version based on semantic versioning rules"""
        major, minor, patch = map(int, self.version.split('.'))
        if bump_type == 'major':
            major += 1
            minor = 0
            patch = 0
        elif bump_type == 'minor':
            minor += 1
            patch = 0
        else:  # patch
            patch += 1
        self.version = f"{major}.{minor}.{patch}"
        self.mutation_history.append({
            'version': self.version,
            'bump_type': bump_type,
            'timestamp': datetime.now().timestamp(),
            'changes': self.predicted_changes
        })
    
    def get_versioned_snapshot(self, version: str) -> Optional['WebsiteDNA']:
        """Get a snapshot of this DNA at a specific version"""
        if self.version == version:
            return self
        
        # Find version in history (stubbed; in full impl, query DB)
        for hist in self.mutation_history:
            if hist['version'] == version:
                # Reconstruct from history (simplified)
                snapshot = WebsiteDNA(
                    domain=self.domain,
                    version=version,
                    timestamp=hist['timestamp'],
                    structure_hash=hist.get('structure_hash', self.structure_hash),
                    page_structure=self.page_structure.copy(),
                    # ...copy other fields...
                )
                return snapshot
        return None
    
    def rollback_version(self, target_version: str):
        """Rollback to previous DNA version"""
        snapshot = self.get_versioned_snapshot(target_version)
        if snapshot:
            self.version = snapshot.version
            self.structure_hash = snapshot.structure_hash
            self.page_structure = snapshot.page_structure
            self.mutation_history = [h for h in self.mutation_history if h['version'] <= target_version]
            logger.info(f"Rolled back DNA to version {target_version}")
            return True
        return False
    
    def _calculate_diff(self, result: Dict) -> Dict:
        """Calculate diff between current and previous state"""
        # Simplified diff calculation
        return {
            'changed_fields': list(result.get('changed_fields', [])),
            'mutation_score': result.get('mutation_score', 0.0)
        }
    
    def compress(self) -> bytes:
        """Compress DNA for storage using MessagePack + LZMA"""
        data = {
            'd': self.domain,
            't': int(self.timestamp),
            'h': self.structure_hash[:16],
            'p': self.page_type[:10],
            'f': self.framework_flags,
            'e': self.element_signature,
            'perf': self.performance_hints,
            'struct': self.page_structure,
            'strat': {
                name: asdict(strat) 
                for name, strat in self.strategies.items()
            }
        }
        return lzma.compress(msgpack.packb(data))
    
    def get_analytics(self) -> Dict:
        """Get comprehensive analytics about this website's DNA"""
        return {
            'domain': self.domain,
            'last_update': self.last_scraped.isoformat(),
            'success_metrics': {
                'success_rate': self.success_rate,
                'avg_load_time_ms': self.avg_load_time_ms,
                'total_strategies': len(self.strategies)
            },
            'structure_health': {
                'layout_changes': self.layout_changes_detected,
                'selector_count': len(self.page_structure),
                'selector_evolution_count': len(self.content_update_patterns.get('selector_evolution', []))
            },
            'protection_metrics': {
                'captcha_frequency': self.captcha_frequency,
                'rate_limit_threshold': self.rate_limit_threshold,
                'stealth_level': self.stealth_requirements.get('level', 'medium')
            },
            'freshness': {
                'scrape_frequency_hours': self.scrape_frequency_hours,
                'data_freshness_hours': self.data_freshness_hours,
                'is_fresh': self.is_fresh()
            },
            'technical': {
                'framework_flags': self.framework_flags,
                'page_type': self.page_type,
                'performance_hints': self.performance_hints
            }
        }
    
    @classmethod
    def decompress(cls, data: bytes) -> 'WebsiteDNA':
        """Reconstruct DNA from compressed storage"""
        unpacked = msgpack.unpackb(lzma.decompress(data))
        dna = cls(domain=unpacked['d'])
        dna.timestamp = unpacked['t']
        dna.structure_hash = unpacked['h']
        dna.page_type = unpacked['p']
        dna.framework_flags = unpacked['f']
        dna.element_signature = unpacked['e']
        dna.performance_hints = unpacked['perf']
        dna.page_structure = unpacked['struct']
        
        # Reconstruct strategies
        for name, strat_data in unpacked.get('strat', {}).items():
            dna.strategies[name] = ScrapingStrategy(**strat_data)
        
        return dna