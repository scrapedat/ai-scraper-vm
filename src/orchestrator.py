"""
AI Scraper VM Orchestrator
Main coordination and management system with VM orchestration
"""
import asyncio
import json
import logging
import signal
import sys
import time
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Any, TypedDict
from enum import Enum
from dataclasses import dataclass, field

from .ai_scraper import AIWebScraper
from .mqtt_client import ScraperMQTTClient
from .extension_manager import ExtensionManager
from .vm_orchestrator import VMOrchestrator

# Frankenstein-db integration
import sys
sys.path.insert(0, '/home/b/teamai/frankenstein-db/src')
try:
    from scraping_config_manager import ScrapingConfigManager
    from redis_store import RedisContextStore
    FRANKENSTEIN_AVAILABLE = True
except ImportError as e:
    print(f"Warning: Frankenstein-db not available: {e}")
    FRANKENSTEIN_AVAILABLE = False
    ScrapingConfigManager = None
    RedisContextStore = None

# Ollama for AI processing
import requests

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class ScrapingTask(TypedDict):
    """A task to be executed by the scraper"""
    id: str
    url: str
    params: Dict[str, Any]
    state: str
    version: str = "1.0.0"  # Task version for rollback

class ScraperTaskState(Enum):
    """States for a scraping task"""
    PLANNING = "planning"
    EXECUTING = "executing"
    EVALUATING = "evaluating"
    COMPLETED = "completed"
    FAILED = "failed"

class ScraperPlanStep(TypedDict):
    """A step in the scraping plan"""
    action: str  # Type of action to perform
    description: str  # Description of what this step does
    params: Dict  # Parameters for the action
    validation: Dict  # Success criteria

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
    reason: str = ""
    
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
    
    # Mutation prediction
    mutation_probability: float = 0.0
    predicted_changes: List[Dict] = field(default_factory=list)
    stability_score: float = 1.0
    change_frequency: Dict[str, float] = field(default_factory=dict)
    
    # Content DNA
    content_update_patterns: Dict = field(default_factory=dict)
    data_freshness_hours: int = 24
    last_scraped: datetime = field(default_factory=datetime.now)
    scrape_frequency_hours: int = 24
    
    # Plan-Execute optimization
    strategies: Dict[str, ScrapingStrategy] = field(default_factory=dict)
    plan_patterns: List[Dict] = field(default_factory=list)
    framework_specific_steps: Dict[str, List[Dict]] = field(default_factory=dict)
    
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
    
    def is_fresh(self) -> bool:
        """Check if data is still fresh based on update patterns"""
        if not self.last_scraped:
            return False
        age = (datetime.now() - self.last_scraped).total_seconds() / 3600
        return age < self.data_freshness_hours
    
    def get_best_strategy(self) -> Optional[ScrapingStrategy]:
        """Get the most successful strategy for this website"""
        if not self.strategies:
            return None
        return max(self.strategies.values(), key=lambda s: s.success_rate)
    
    def generate_strategy(self, context: Optional[Dict] = None) -> ScrapingStrategy:
        """Generate intelligent scraping strategy based on DNA state"""
        if self.is_fresh():
            return ScrapingStrategy(
                name='cache',
                strategy_type='use_cache',
                stealth_level='none',
                delay_ms=0,
                estimated_time_seconds=1,
                reason='Data is fresh'
            )
        
        # Check for successful strategies
        best_strategy = self.get_best_strategy()
        if best_strategy and best_strategy.success_rate > 0.8:
            return best_strategy
        
        # Generate based on DNA
        if self.captcha_frequency > 0.3:
            return ScrapingStrategy(
                name='stealth',
                strategy_type='careful',
                stealth_level='maximum',
                delay_ms=8000,
                retry_attempts=2,
                use_proxy=True,
                estimated_time_seconds=90,
                reason=f'High captcha frequency ({self.captcha_frequency:.1f})'
            )
        
        if self.layout_changes_detected > 3:
            return ScrapingStrategy(
                name='adaptive',
                strategy_type='adaptive',
                stealth_level='high',
                delay_ms=3000,
                known_selectors=self.page_structure,
                estimated_time_seconds=self.avg_load_time_ms // 1000 + 20,
                reason=f'Frequent layout changes ({self.layout_changes_detected})'
            )
        
        if self.success_rate < 0.5:
            return ScrapingStrategy(
                name='careful',
                strategy_type='careful',
                stealth_level='high',
                delay_ms=5000,
                retry_attempts=3,
                use_proxy=True,
                timeout_seconds=60,
                estimated_time_seconds=120,
                reason=f'Low success rate ({self.success_rate:.1f}%)'
            )
        
        # Default strategy
        return ScrapingStrategy(
            name='normal',
            strategy_type='normal',
            stealth_level='medium',
            delay_ms=1500,
            known_selectors=self.page_structure,
            estimated_time_seconds=self.avg_load_time_ms // 1000 + 10,
            reason='Standard approach based on stable DNA'
        )
    
    def update_from_result(self, result: Dict):
        """Update DNA based on scraping results"""
        self.last_scraped = datetime.now()
        
        # Update success rate
        success = result.get('success', False)
        old_weight, new_weight = 0.7, 0.3
        self.success_rate = (old_weight * self.success_rate + new_weight * float(success))
        
        # Update load time
        if 'load_time_ms' in result:
            self.avg_load_time_ms = int(
                old_weight * self.avg_load_time_ms + 
                new_weight * result['load_time_ms']
            )
        
        # Update selectors and track changes
        if 'selectors_used' in result:
            self.update_structure(result['selectors_used'])
        
        # Update anti-bot measures
        errors = result.get('errors', [])
        for error in errors:
            error_str = str(error).lower()
            if 'captcha' in error_str:
                self.captcha_frequency += 0.1
                self.stealth_requirements['level'] = 'high'
            elif 'rate limit' in error_str:
                self.rate_limit_threshold = max(50, self.rate_limit_threshold - 10)
        
        # Update strategy metrics
        strategy_name = result.get('strategy', 'default')
        if strategy_name in self.strategies:
            self.strategies[strategy_name].update_metrics(
                success=success,
                execution_time=result.get('execution_time', 0.0),
                error=result.get('error')
            )
        
        # Increment version if significant changes
        if 'structure_changed' in result and result['structure_changed']:
            self.increment_version('minor')
        elif success:
            self.increment_version('patch')
    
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
                    self.increment_version('minor')
                    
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
        else:
            # First time seeing this structure
            self.selector_stability = {k: 1.0 for k in new_structure.keys()}
        
        self.page_structure = new_structure
        self.structure_hash = hashlib.sha256(
            json.dumps(new_structure, sort_keys=True).encode()
        ).hexdigest()
    
    def get_analytics(self) -> Dict:
        """Get comprehensive analytics about this website's DNA"""
        return {
            'domain': self.domain,
            'version': self.version,
            'last_update': self.last_scraped.isoformat(),
            'success_metrics': {
                'success_rate': self.success_rate,
                'avg_load_time_ms': self.avg_load_time_ms,
                'total_strategies': len(self.strategies)
            },
            'structure_health': {
                'layout_changes': self.layout_changes_detected,
                'selector_count': len(self.page_structure),
                'stability_score': self.stability_score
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
            },
            'evolution': {
                'generation': self.generation,
                'mutation_score': self.mutation_score,
                'version_history': self.mutation_history[-5:]  # Last 5 versions
            }
        }

class AIScraperOrchestrator:
    """Main orchestrator for the AI scraper VM system with nested VM management using Plan-Execute loop"""
    
    def __init__(self, workspace_path: str = "/home/b/teamai/production-VMs/ai-scraper-vm"):
        self.workspace_path = Path(workspace_path)
        
        # Core components
        self.mqtt_client = ScraperMQTTClient()
        self.ai_scraper = AIWebScraper(self.mqtt_client)
        self.extension_manager = ExtensionManager(str(self.workspace_path / "extension"))
        self.vm_orchestrator = VMOrchestrator(workspace_path)

        # Frankenstein-db integration
        if FRANKENSTEIN_AVAILABLE:
            self.config_manager = ScrapingConfigManager(
                config_dir="/home/b/teamai/frankenstein-db/scraping_configs"
            )
            self.redis_store = RedisContextStore()
        else:
            self.config_manager = None
            self.redis_store = None

        # Ollama client
        self.ollama_url = "http://localhost:11434/api/generate"

        # State management
        self.active_tasks: Dict[str, Any] = {}
        self.task_queue: List[Dict[str, Any]] = []
        self.system_status = "initializing"
        self.running = False
        
        # Plan-Execute state
        self.current_plans: Dict[str, List[ScraperPlanStep]] = {}
        self.plan_step_indices: Dict[str, int] = {}

        # Configuration
        self.max_concurrent_tasks = 5
        self.auto_scale_vms = True
        self.min_vms = 1
        self.max_vms = 5

        logger.info(f"🤖 AI Scraper Orchestrator initialized - Workspace: {workspace_path}")

    def call_ollama(self, prompt: str, model: str = "llama2") -> str:
        """Call Ollama API for AI processing"""
        try:
            payload = {
                "model": model,
                "prompt": prompt,
                "stream": False
            }

            response = requests.post(self.ollama_url, json=payload, timeout=30)
            response.raise_for_status()

            result = response.json()
            return result.get("response", "")

        except Exception as e:
            logger.error(f"Error calling Ollama: {e}")
            return ""

    async def _generate_task_plan(self, task: Dict[str, Any]) -> Optional[List[ScraperPlanStep]]:
        """Generate a plan for executing a scraping task using DNA-based optimization"""
        try:
            url = task.get('url')
            if not url:
                logger.error("Task missing URL")
                return None
                
            # Get domain intelligence from frankenstein-db
            domain = url.split('/')[2]
            dna = await self.get_website_dna(domain) if FRANKENSTEIN_AVAILABLE else None
            
            # Initialize plan with DNA-optimized parameters
            timeout = dna.avg_load_time_ms if dna else 300
            base_plan = [
                {
                    'action': 'initialize',
                    'description': 'Initialize browser and load URL',
                    'params': {
                        'url': url,
                        'timeout': timeout,
                        'framework_hints': self._get_framework_hints(dna) if dna else {},
                        'dna_version': dna.version if dna else task.get('version', '1.0.0')  # Use DNA version
                    },
                    'validation': {
                        'required': ['page_loaded', 'initial_html'],
                        'timing': {'max_load_time': timeout * 1.5}
                    }
                },
                {
                    'action': 'analyze',
                    'description': 'Analyze page structure and content',
                    'params': {
                        'selectors': task.get('selectors', {}),
                        'known_patterns': dna.plan_patterns if dna else [],
                        'fallback_version': dna.version if dna else None  # For rollback
                    },
                    'validation': {
                        'required': ['dom_analyzed', 'elements_found'],
                        'optimal': ['structure_matched'] if dna else []
                    }
                }
            ]
            
            # Add DNA-specific steps if available
            if dna:
                strategy = dna.generate_strategy()
                base_plan.append({
                    'action': 'execute_strategy',
                    'description': f"Execute {strategy.name} strategy (DNA v{dna.version})",
                    'params': {
                        'strategy': strategy,
                        'known_selectors': dna.page_structure,
                        'current_dna_version': dna.version  # Track for rollback
                    },
                    'validation': {'required': ['strategy_complete']}
                })
                # Increment DNA version for this plan
                dna.increment_version('patch')
                await self.update_website_dna(domain, dna)
        
            # Add data extraction step
            base_plan.append({
                'action': 'extract',
                'description': 'Extract target data',
                'params': {'data_points': task.get('data_points', [])},
                'validation': {'required': ['data_extracted']}
            })
            
            return base_plan
            
        except Exception as e:
            logger.error(f"Error generating plan: {str(e)}")
            return None
    
    async def _execute_step(self, task_id: str, step: ScraperPlanStep, vm_id: str) -> bool:
        """Execute a single step in the task plan with versioning support"""
        try:
            # Send step to VM via MQTT
            step_result = await self.mqtt_client.publish_and_wait(
                f"vm/{vm_id}/execute",
                {
                    'task_id': task_id,
                    'step': step,
                    'task_version': self.active_tasks[task_id]['task'].get('version', '1.0.0')  # Pass task version
                },
                timeout=300  # 5 minute timeout
            )
            
            # Validate step results
            if not step_result:
                return False
                
            required_fields = step['validation'].get('required', [])
            success = all(field in step_result for field in required_fields)
            
            # Rollback if version mismatch or failure
            if not success and 'current_dna_version' in step.get('params', {}):
                dna_version = step['params']['current_dna_version']
                if dna_version != self.active_tasks[task_id]['task'].get('version', '1.0.0'):
                    logger.warning(f"Version mismatch in step {step['action']}, rolling back to {dna_version}")
                    # Trigger rollback logic (e.g., retry with previous DNA version)
                    await self.rollback_to_version(task_id, dna_version)
            
            return success
            
        except Exception as e:
            logger.error(f"Error executing step: {str(e)}")
            return False
    
    async def rollback_to_version(self, task_id: str, version: str):
        """Rollback task to previous DNA version on failure"""
        try:
            domain = self.active_tasks[task_id]['task'].get('url', '').split('/')[2]
            if FRANKENSTEIN_AVAILABLE:
                dna = await self.get_website_dna(domain)
                if dna and dna.version != version:
                    # Fetch previous version from history (stubbed)
                    prev_dna = await self.get_previous_dna_version(domain, version)
                    if prev_dna:
                        await self.update_website_dna(domain, prev_dna)
                        logger.info(f"Rolled back to DNA version {version} for task {task_id}")
                        # Re-generate plan with previous version
                        task = self.active_tasks[task_id]['task']
                        new_plan = await self._generate_task_plan(task)
                        if new_plan:
                            self.current_plans[task_id] = new_plan
                            self.plan_step_indices[task_id] = 0
        except Exception as e:
            logger.error(f"Rollback failed for task {task_id}: {e}")

    async def _handle_step_failure(self, task_id: str, failed_step: ScraperPlanStep):
        """Handle failure of a plan step"""
        logger.error(f"Step failed for task {task_id}: {failed_step['description']}")
        
        task = self.active_tasks[task_id]['task']
        task['state'] = ScraperTaskState.FAILED
        task['error'] = f"Failed at step: {failed_step['description']}"
        
        # Cleanup
        await self._handle_task_failure(task_id, task['error'])
    
    async def _handle_task_failure(self, task_id: str, error: str):
        """Handle complete task failure"""
        if task_id in self.active_tasks:
            self.active_tasks[task_id]['status'] = 'failed'
            self.active_tasks[task_id]['error'] = error
            self.active_tasks[task_id]['end_time'] = datetime.now()
        
        # Clean up plan state
        self.current_plans.pop(task_id, None)
        self.plan_step_indices.pop(task_id, None)
    
    async def _complete_task(self, task_id: str):
        """Handle successful task completion and update DNA"""
        logger.info(f"Task completed successfully: {task_id}")
        
        if task_id in self.active_tasks:
            task_info = self.active_tasks[task_id]
            task_info['status'] = 'completed'
            task_info['end_time'] = datetime.now()
            task_info['task']['state'] = ScraperTaskState.COMPLETED
            
            # Update DNA with successful execution data
            if FRANKENSTEIN_AVAILABLE:
                try:
                    url = task_info['task'].get('url')
                    if url:
                        domain = url.split('/')[2]
                        dna = await self.get_website_dna(domain)
                        if dna:
                            # Update strategy success rates
                            strategy = task_info.get('strategy', 'default')
                            current_rate = dna.successful_strategies.get(strategy, 0.0)
                            attempts = dna.strategy_attempts.get(strategy, 0)
                            dna.successful_strategies[strategy] = (
                                (current_rate * attempts + 1.0) / (attempts + 1)
                            )
                            dna.strategy_attempts[strategy] = attempts + 1
                            
                            # Update execution times
                            execution_time = (task_info['end_time'] - task_info['start_time']).total_seconds()
                            current_avg = dna.avg_execution_time.get(strategy, 0.0)
                            dna.avg_execution_time[strategy] = (
                                (current_avg * attempts + execution_time) / (attempts + 1)
                            )
                            
                            # Store successful plan pattern
                            if task_id in self.current_plans:
                                dna.plan_patterns.append({
                                    'plan': self.current_plans[task_id],
                                    'success_rate': 1.0,
                                    'last_success': datetime.now().timestamp()
                                })
                                
                            # Update DNA in database
                            await self.update_website_dna(domain, dna)
                except Exception as e:
                    logger.error(f"Error updating DNA after success: {e}")
        
        # Clean up plan state
        self.current_plans.pop(task_id, None)
        self.plan_step_indices.pop(task_id, None)
    
    async def get_scraping_config_for_domain(self, domain: str):
        """Retrieve scraping configuration from frankenstein-db."""
        if not FRANKENSTEIN_AVAILABLE or not self.config_manager:
            logger.warning("Frankenstein-db not available")
            return None

        try:
            config = await self.config_manager.get_config_from_redis(domain)
            if config:
                logger.info(f"Retrieved scraping config for {domain} from frankenstein-db")
                return config
            else:
                logger.warning(f"No scraping config found for {domain}")
                return None
        except Exception as e:
            logger.error(f"Error retrieving config for {domain}: {e}")
            return None

    async def get_website_dna(self, domain: str):
        """Retrieve website DNA from frankenstein-db."""
        if not FRANKENSTEIN_AVAILABLE or not self.redis_store:
            logger.warning("Frankenstein-db not available")
            return None

        try:
            dna = await self.redis_store.get_cached_dna(domain)
            if dna:
                logger.debug(f"Retrieved DNA for {domain}")
                return dna
            return None
        except Exception as e:
            logger.error(f"Error retrieving DNA for {domain}: {e}")
            return None

    def signal_handler(self, signum, frame):
        """Handle shutdown signals"""
        logger.info("🛑 Received shutdown signal, cleaning up...")
        self.running = False
    
    async def initialize(self):
        """Initialize all orchestrator components"""
        try:
            logger.info("🔄 Initializing AI Scraper Orchestrator...")
            
            # Initialize MQTT client
            if not self.mqtt_client.connect():
                logger.error("❌ Failed to connect MQTT client")
                return False

            # Initialize VM orchestrator
            if not await self.vm_orchestrator.initialize():
                logger.error("❌ Failed to initialize VM orchestrator")
                return False

            # Initialize AI scraper
            if not await self.ai_scraper.initialize():
                logger.error("❌ Failed to initialize AI scraper")
                return False
            
            # Start task processor
            asyncio.create_task(self.task_processor())
            
            # Start auto-scaling monitor
            if self.auto_scale_vms:
                asyncio.create_task(self.auto_scale_monitor())
            
            # Setup initial VMs
            await self.setup_initial_vms()
            
            self.system_status = "ready"
            logger.info("✅ AI Scraper Orchestrator ready")
            
            return True
            
        except Exception as e:
            logger.error(f"❌ Failed to initialize orchestrator: {e}")
            self.system_status = "error"
            return False
    
    async def setup_initial_vms(self):
        """Setup initial VM instances"""
        try:
            logger.info(f"🚀 Setting up {self.min_vms} initial VM instances...")
            
            for i in range(self.min_vms):
                vm_id = await self.vm_orchestrator.create_vm_instance()
                logger.info(f"✅ Initial VM created: {vm_id}")
            
        except Exception as e:
            logger.error(f"❌ Failed to setup initial VMs: {e}")
    
    async def submit_scraping_task(self, task: Dict[str, Any]) -> str:
        """Submit a scraping task for processing"""
        try:
            # Generate task ID
            task_id = f"task_{int(time.time())}_{len(self.task_queue)}"
            task['id'] = task_id
            
            # Generate plan for task
            plan = await self._generate_task_plan(task)
            if plan:
                self.current_plans[task_id] = plan
                self.plan_step_indices[task_id] = 0
                task['state'] = ScraperTaskState.PLANNING
                
                # Add to queue
                self.task_queue.append(task)
                logger.info(f"📋 Task submitted with {len(plan)} steps: {task_id}")
            else:
                logger.error(f"Failed to generate plan for task: {task_id}")
                task['state'] = ScraperTaskState.FAILED
            
            task['status'] = 'queued'
            task['submitted_at'] = datetime.now().isoformat()
            
            return task_id
            
        except Exception as e:
            logger.error(f"❌ Failed to submit task: {e}")
            raise

    async def task_processor(self):
        """Process tasks from the queue"""
        while True:
            try:
                # Process pending tasks
                if self.task_queue and len(self.active_tasks) < self.max_concurrent_tasks:
                    task = self.task_queue.pop(0)
                    asyncio.create_task(self.execute_task(task))
                
                await asyncio.sleep(1)
                
            except Exception as e:
                logger.error(f"Task processor error: {e}")
                await asyncio.sleep(5)
    
    async def execute_task(self, task: Dict[str, Any]):
        """Execute a scraping task using the Plan-Execute loop"""
        task_id = task['id']
        
        try:
            logger.info(f"🎯 Executing task: {task_id}")
            
            # Mark task as active
            self.active_tasks[task_id] = {
                'task': task,
                'start_time': datetime.now(),
                'status': 'running'
            }
            
            # Get the task's plan
            plan = self.current_plans.get(task_id)
            if not plan:
                raise Exception(f"No plan found for task {task_id}")
                
            # Execute each step in the plan
            step_index = self.plan_step_indices[task_id]
            while step_index < len(plan):
                step = plan[step_index]
                task['state'] = ScraperTaskState.EXECUTING
                
                logger.info(f"Executing step {step_index + 1}/{len(plan)}: {step['description']}")
                
                # Assign step to VM
                vm_id = await self.vm_orchestrator.assign_task_to_vm({
                    **task,
                    'step': step,
                    'step_index': step_index
                })
                
                # Execute the step
                success = await self._execute_step(task_id, step, vm_id)
                
                if success:
                    # Move to next step
                    step_index += 1
                    self.plan_step_indices[task_id] = step_index
                    task['state'] = ScraperTaskState.EVALUATING
                else:
                    # Handle step failure
                    await self._handle_step_failure(task_id, step)
                    return
                    
            # All steps completed
            await self._complete_task(task_id)
            
        except Exception as e:
            logger.error(f"Error executing task {task_id}: {str(e)}")
            task['state'] = ScraperTaskState.FAILED
            await self._handle_task_failure(task_id, str(e))
            
            # Mark task as completed
            result = {
                'task_id': task_id,
                'status': 'completed',
                'vm_id': vm_id,
                'data': {'sample': 'scraped_data'},
                'completed_at': datetime.now().isoformat()
            }
            
            logger.info(f"✅ Task completed: {task_id}")
            
            # Clean up
            if task_id in self.active_tasks:
                del self.active_tasks[task_id]
            
            return result
            
        except Exception as e:
            logger.error(f"❌ Task execution failed: {task_id} - {e}")
            
            # Mark task as failed
            if task_id in self.active_tasks:
                self.active_tasks[task_id]['status'] = 'failed'
                self.active_tasks[task_id]['error'] = str(e)
                
                # Clean up after delay
                await asyncio.sleep(10)
                if task_id in self.active_tasks:
                    del self.active_tasks[task_id]
    
    async def auto_scale_monitor(self):
        """Monitor and auto-scale VM instances based on load"""
        while True:
            try:
                active_vms = await self.vm_orchestrator.list_vm_instances()
                ready_vms = [vm for vm in active_vms if vm['status'] == 'ready']
                
                # Calculate load metrics
                queue_length = len(self.task_queue)
                active_task_count = len(self.active_tasks)
                total_load = queue_length + active_task_count
                
                current_vm_count = len(ready_vms)
                
                # Scale up if high load
                if total_load > current_vm_count * 2 and current_vm_count < self.max_vms:
                    logger.info(f"📈 Scaling up VMs - Load: {total_load}, VMs: {current_vm_count}")
                    await self.vm_orchestrator.create_vm_instance()
                
                # Scale down if low load
                elif total_load < current_vm_count * 0.5 and current_vm_count > self.min_vms:
                    logger.info(f"📉 Scaling down VMs - Load: {total_load}, VMs: {current_vm_count}")
                    # Find least loaded VM to destroy
                    # This is simplified - production should be more sophisticated
                    if ready_vms:
                        vm_to_remove = ready_vms[-1]  # Remove last VM
                        await self.vm_orchestrator.destroy_vm_instance(vm_to_remove['vm_id'])
                
                await asyncio.sleep(60)  # Check every minute
                
            except Exception as e:
                logger.error(f"Auto-scale monitor error: {e}")
                await asyncio.sleep(30)
    
    async def get_system_status(self) -> Dict[str, Any]:
        """Get comprehensive system status"""
        try:
            vm_instances = await self.vm_orchestrator.list_vm_instances()
            
            return {
                'system_status': self.system_status,
                'timestamp': datetime.now().isoformat(),
                'tasks': {
                    'queued': len(self.task_queue),
                    'active': len(self.active_tasks),
                    'max_concurrent': self.max_concurrent_tasks
                },
                'vms': {
                    'total': len(vm_instances),
                    'ready': len([vm for vm in vm_instances if vm['status'] == 'ready']),
                    'instances': vm_instances
                },
                'components': {
                    'mqtt_client': 'ready' if self.mqtt_client else 'not_initialized',
                    'ai_scraper': 'ready' if self.ai_scraper else 'not_initialized',
                    'extension_manager': 'ready' if self.extension_manager else 'not_initialized',
                    'vm_orchestrator': 'ready' if self.vm_orchestrator else 'not_initialized'
                }
            }
            
        except Exception as e:
            logger.error(f"Failed to get system status: {e}")
            return {'error': str(e)}
    
    async def run_demo(self):
        """Run a demonstration of the scraping system"""
        try:
            logger.info("🎭 Running AI Scraper demo...")
            
            # Submit test tasks
            test_tasks = [
                {
                    'url': 'https://httpbin.org/',
                    'selectors': {'title': 'title', 'headings': 'h1, h2'},
                    'description': 'Test scraping httpbin.org'
                },
                {
                    'url': 'https://example.com/',
                    'selectors': {'title': 'title', 'content': 'p'},
                    'description': 'Test scraping example.com'
                }
            ]
            
            for task in test_tasks:
                task_id = await self.submit_scraping_task(task)
                logger.info(f"📋 Demo task submitted: {task_id}")
            
            # Wait for tasks to complete
            logger.info("⏳ Waiting for demo tasks to complete...")
            await asyncio.sleep(30)
            
            # Show final status
            status = await self.get_system_status()
            logger.info(f"📊 Demo completed - Status: {status}")
            
        except Exception as e:
            logger.error(f"❌ Demo failed: {e}")
    
    async def run(self):
        """Main orchestrator run method"""
        try:
            # Setup signal handlers
            signal.signal(signal.SIGINT, self.signal_handler)
            signal.signal(signal.SIGTERM, self.signal_handler)
            
            self.running = True
            logger.info("🚀 Starting AI Scraper VM Orchestrator...")
            
            # Initialize all components
            if not await self.initialize():
                logger.error("❌ Failed to initialize orchestrator")
                return False
            
            logger.info("✅ All components initialized successfully!")
            
            # Run demo
            await self.run_demo()
            
            # Keep running
            logger.info("🔄 System running... Press Ctrl+C to stop")
            while self.running:
                await asyncio.sleep(1)
            
            return True
            
        except Exception as e:
            logger.error(f"❌ Orchestrator failed: {e}")
            return False
        finally:
            await self.cleanup()
    
    async def cleanup(self):
        """Cleanup all resources"""
        logger.info("🧹 Cleaning up resources...")
        
        try:
            # Cleanup VM orchestrator
            if self.vm_orchestrator:
                await self.vm_orchestrator.shutdown()

            # Cleanup AI scraper
            if self.ai_scraper:
                await self.ai_scraper.cleanup()

            # Cleanup MQTT client
            if self.mqtt_client:
                self.mqtt_client.disconnect()
            
            logger.info("✅ Cleanup completed")
            
        except Exception as e:
            logger.error(f"Cleanup error: {e}")

async def main():
    """Main entry point"""
    orchestrator = AIScraperOrchestrator()
    await orchestrator.run()

if __name__ == "__main__":
    asyncio.run(main())
