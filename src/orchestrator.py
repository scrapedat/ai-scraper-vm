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
from typing import Dict, List, Optional, Any

from .ai_scraper import AIScraper
from .mqtt_client import MQTTClient
from .extension_manager import ExtensionManager
from .vm_orchestrator import VMOrchestrator

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class AIScraperOrchestrator:
    """Main orchestrator for the AI scraper VM system with nested VM management"""
    
    def __init__(self, workspace_path: str = "/home/b/teamai/ai-scraper-vm"):
        self.workspace_path = Path(workspace_path)
        
        # Core components
        self.mqtt_client = MQTTClient()
        self.ai_scraper = AIScraper()
        self.extension_manager = ExtensionManager(self.workspace_path / "extension")
        self.vm_orchestrator = VMOrchestrator(workspace_path)
        
        # State management
        self.active_tasks: Dict[str, Any] = {}
        self.task_queue: List[Dict[str, Any]] = []
        self.system_status = "initializing"
        self.running = False
        
        # Configuration
        self.max_concurrent_tasks = 5
        self.auto_scale_vms = True
        self.min_vms = 1
        self.max_vms = 5
        
        logger.info(f"🤖 AI Scraper Orchestrator initialized - Workspace: {workspace_path}")
    
    def signal_handler(self, signum, frame):
        """Handle shutdown signals"""
        logger.info("🛑 Received shutdown signal, cleaning up...")
        self.running = False
    
    async def initialize(self):
        """Initialize all orchestrator components"""
        try:
            logger.info("🔄 Initializing AI Scraper Orchestrator...")
            
            # Initialize MQTT client
            if not await self.mqtt_client.initialize():
                logger.error("❌ Failed to initialize MQTT client")
                return False
            
            # Initialize extension manager
            if not await self.extension_manager.initialize():
                logger.error("❌ Failed to initialize extension manager")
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
        """Execute a scraping task"""
        task_id = task['id']
        
        try:
            logger.info(f"🎯 Executing task: {task_id}")
            
            # Mark task as active
            self.active_tasks[task_id] = {
                'task': task,
                'start_time': datetime.now(),
                'status': 'running'
            }
            
            # Assign task to VM
            vm_id = await self.vm_orchestrator.assign_task_to_vm(task)
            task['assigned_vm'] = vm_id
            
            # Execute scraping logic
            # This would involve:
            # 1. Sending task to assigned VM via MQTT
            # 2. Monitoring task progress
            # 3. Collecting results
            # 4. Handling errors and retries
            
            # Simulate task execution for now
            await asyncio.sleep(5)
            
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
                await self.mqtt_client.cleanup()
            
            # Cleanup extension manager
            if self.extension_manager:
                await self.extension_manager.cleanup()
            
            logger.info("✅ Cleanup completed")
            
        except Exception as e:
            logger.error(f"Cleanup error: {e}")

async def main():
    """Main entry point"""
    orchestrator = AIScraperOrchestrator()
    await orchestrator.run()

if __name__ == "__main__":
    asyncio.run(main())
