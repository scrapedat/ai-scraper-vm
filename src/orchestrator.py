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
from datetime i    async def submit_scraping_task(self, task: Dict[str, Any]) -> str:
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
        
        return task_idom pathlib import Path
from typing import Dict, List, Optional, Any, TypedDict
from dataclasses import dataclass
from enum import Enum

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
            timeout = dna.optimal_timeout if dna else 300
            base_plan = [
                {
                    'action': 'initialize',
                    'description': 'Initialize browser and load URL',
                    'params': {
                        'url': url,
                        'timeout': timeout,
                        'framework_hints': self._get_framework_hints(dna) if dna else {}
                    },
                    'validation': {
                        'required': ['page_loaded', 'initial_html'],
                        'timing': {'max_load_time': dna.performance_hints.get('avg_load_time', 30000) * 1.5 if dna else 30000}
                    }
                },
                {
                    'action': 'analyze',
                    'description': 'Analyze page structure and content',
                    'params': {
                        'selectors': task.get('selectors', {}),
                        'known_patterns': dna.plan_patterns if dna else []
                    },
                    'validation': {
                        'required': ['dom_analyzed', 'elements_found'],
                        'optimal': ['structure_matched'] if dna else []
                    }
                }
            ]
            
            # Add DNA-specific steps if available
            if dna and 'strategies' in dna:
                for strategy in dna['strategies']:
                    base_plan.append({
                        'action': 'execute_strategy',
                        'description': f"Execute {strategy['name']} strategy",
                        'params': strategy,
                        'validation': {'required': ['strategy_complete']}
                    })
            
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
        """Execute a single step in the task plan"""
        try:
            # Send step to VM via MQTT
            step_result = await self.mqtt_client.publish_and_wait(
                f"vm/{vm_id}/execute",
                {
                    'task_id': task_id,
                    'step': step
                },
                timeout=300  # 5 minute timeout
            )
            
            # Validate step results
            if not step_result:
                return False
                
            required_fields = step['validation'].get('required', [])
            return all(field in step_result for field in required_fields)
            
        except Exception as e:
            logger.error(f"Error executing step: {str(e)}")
            return False
    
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
            task_id = task.get('id', f'task_{int(time.time() * 1000)}')
            task['id'] = task_id
            task['status'] = 'queued'
            task['submitted_at'] = datetime.now().isoformat()
            
            # Add to queue
            self.task_queue.append(task)
            
            logger.info(f"📋 Task submitted: {task_id}")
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
