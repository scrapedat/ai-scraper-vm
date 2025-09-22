"""
Browser VM Agent
Manages the browser VM instance and coordinates with the main orchestrator
"""
import asyncio
import json
import logging
import os
import psutil
import time
from datetime import datetime
from typing import Dict, Any, Optional

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class BrowserVMAgent:
    """Agent that manages this browser VM instance"""
    
    def __init__(self):
        self.vm_id = os.environ.get('AI_SCRAPER_VM_ID', f'vm-browser-extension-{int(time.time())}')
        self.mqtt_broker = os.environ.get('MQTT_BROKER_HOST', 'localhost')
        self.mqtt_port = int(os.environ.get('MQTT_BROKER_PORT', 1883))
        self.chrome_debug_port = 9222
        
        self.start_time = time.time()
        self.status = 'initializing'
        self.active_tasks = {}
        self.performance_metrics = {}
        
        logger.info(f"🤖 Browser VM Agent starting - ID: {self.vm_id}")
    
    async def initialize(self):
        """Initialize the VM agent"""
        try:
            logger.info("🔄 Initializing Browser VM Agent...")
            
            # Wait for Chrome to be ready
            await self.wait_for_chrome()
            
            # Initialize performance monitoring
            self.start_performance_monitoring()
            
            # Setup health monitoring
            asyncio.create_task(self.health_monitor())
            
            # Setup task executor
            asyncio.create_task(self.task_executor())
            
            self.status = 'ready'
            logger.info("✅ Browser VM Agent ready")
            
            return True
            
        except Exception as e:
            logger.error(f"❌ Failed to initialize VM agent: {e}")
            self.status = 'error'
            return False
    
    async def wait_for_chrome(self, timeout=60):
        """Wait for Chrome to be ready"""
        start_time = time.time()
        
        while time.time() - start_time < timeout:
            try:
                # Try to connect to Chrome debug port
                import aiohttp
                async with aiohttp.ClientSession() as session:
                    async with session.get(f'http://localhost:{self.chrome_debug_port}/json') as response:
                        if response.status == 200:
                            logger.info("✅ Chrome browser is ready")
                            return True
            except:
                pass
            
            await asyncio.sleep(1)
        
        raise Exception("Chrome failed to start within timeout")
    
    def start_performance_monitoring(self):
        """Start monitoring system performance"""
        self.performance_metrics = {
            'cpu_percent': 0,
            'memory_percent': 0,
            'memory_used_mb': 0,
            'disk_io': {},
            'network_io': {},
            'chrome_processes': 0
        }
        
        asyncio.create_task(self.monitor_performance())
    
    async def monitor_performance(self):
        """Monitor system performance continuously"""
        while True:
            try:
                # CPU and memory
                self.performance_metrics['cpu_percent'] = psutil.cpu_percent(interval=1)
                memory = psutil.virtual_memory()
                self.performance_metrics['memory_percent'] = memory.percent
                self.performance_metrics['memory_used_mb'] = memory.used / 1024 / 1024
                
                # Chrome processes
                chrome_processes = 0
                for proc in psutil.process_iter(['pid', 'name']):
                    try:
                        if 'chrome' in proc.info['name'].lower():
                            chrome_processes += 1
                    except:
                        pass
                
                self.performance_metrics['chrome_processes'] = chrome_processes
                
                # Log performance periodically
                if int(time.time()) % 30 == 0:  # Every 30 seconds
                    logger.info(f"📊 Performance: CPU {self.performance_metrics['cpu_percent']:.1f}%, "
                              f"Memory {self.performance_metrics['memory_percent']:.1f}%, "
                              f"Chrome processes: {chrome_processes}")
                
                await asyncio.sleep(5)
                
            except Exception as e:
                logger.error(f"Performance monitoring error: {e}")
                await asyncio.sleep(10)
    
    async def health_monitor(self):
        """Monitor VM health and report status"""
        while True:
            try:
                await self.report_health_status()
                await asyncio.sleep(30)  # Report every 30 seconds
            except Exception as e:
                logger.error(f"Health monitoring error: {e}")
                await asyncio.sleep(10)
    
    async def report_health_status(self):
        """Report VM health status"""
        try:
            uptime = time.time() - self.start_time
            
            health_report = {
                'vm_id': self.vm_id,
                'status': self.status,
                'uptime_seconds': int(uptime),
                'timestamp': datetime.now().isoformat(),
                'performance': self.performance_metrics.copy(),
                'active_tasks': len(self.active_tasks),
                'chrome_responsive': await self.check_chrome_responsive()
            }
            
            # In a real implementation, send this via MQTT
            logger.debug(f"📊 Health report: {health_report}")
            
        except Exception as e:
            logger.error(f"Failed to report health status: {e}")
    
    async def check_chrome_responsive(self) -> bool:
        """Check if Chrome is responsive"""
        try:
            import aiohttp
            async with aiohttp.ClientSession() as session:
                async with session.get(
                    f'http://localhost:{self.chrome_debug_port}/json',
                    timeout=aiohttp.ClientTimeout(total=5)
                ) as response:
                    return response.status == 200
        except:
            return False
    
    async def task_executor(self):
        """Execute AI scraping tasks"""
        while True:
            try:
                # In a real implementation, this would:
                # 1. Listen for MQTT task commands
                # 2. Execute scraping operations
                # 3. Report results back
                
                # For now, just maintain the event loop
                await asyncio.sleep(1)
                
            except Exception as e:
                logger.error(f"Task executor error: {e}")
                await asyncio.sleep(5)
    
    async def execute_scraping_task(self, task: Dict[str, Any]) -> Dict[str, Any]:
        """Execute a scraping task"""
        task_id = task.get('id', f'task_{int(time.time())}')
        
        try:
            logger.info(f"🎯 Executing scraping task: {task_id}")
            
            self.active_tasks[task_id] = {
                'task': task,
                'start_time': time.time(),
                'status': 'running'
            }
            
            # Task execution logic would go here
            # For example:
            # 1. Navigate to URL
            # 2. Wait for extension to analyze page
            # 3. Execute AI commands
            # 4. Extract data
            # 5. Return results
            
            # Simulate task execution
            await asyncio.sleep(2)
            
            result = {
                'task_id': task_id,
                'status': 'completed',
                'data': {'extracted': 'sample_data'},
                'execution_time': time.time() - self.active_tasks[task_id]['start_time']
            }
            
            # Clean up task
            del self.active_tasks[task_id]
            
            logger.info(f"✅ Task completed: {task_id}")
            return result
            
        except Exception as e:
            logger.error(f"❌ Task execution failed: {task_id} - {e}")
            
            if task_id in self.active_tasks:
                del self.active_tasks[task_id]
            
            return {
                'task_id': task_id,
                'status': 'failed',
                'error': str(e)
            }
    
    async def shutdown(self):
        """Graceful shutdown"""
        logger.info("🛑 Shutting down Browser VM Agent...")
        self.status = 'shutting_down'
        
        # Cancel active tasks
        for task_id in list(self.active_tasks.keys()):
            logger.info(f"Cancelling task: {task_id}")
            del self.active_tasks[task_id]
        
        logger.info("✅ Browser VM Agent shutdown complete")

async def main():
    """Main entry point"""
    agent = BrowserVMAgent()
    
    try:
        if await agent.initialize():
            logger.info("🔄 Browser VM Agent running...")
            
            # Keep running
            while agent.status != 'shutting_down':
                await asyncio.sleep(1)
        else:
            logger.error("❌ Failed to initialize Browser VM Agent")
            
    except KeyboardInterrupt:
        logger.info("🛑 Received shutdown signal")
    except Exception as e:
        logger.error(f"❌ VM Agent error: {e}")
    finally:
        await agent.shutdown()

if __name__ == "__main__":
    asyncio.run(main())