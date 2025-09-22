"""
VM Orchestration System
Manages multiple browser VM instances with unique labeling and coordination
"""
import asyncio
import docker
import json
import logging
import os
import time
import uuid
from dataclasses import dataclass, asdict
from datetime import datetime
from typing import Dict, List, Optional, Any
from pathlib import Path

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@dataclass
class BrowserVMInstance:
    """Represents a browser VM instance"""
    vm_id: str
    container_id: str
    status: str
    created_at: float
    mqtt_port: int
    chrome_debug_port: int
    vnc_port: int
    assigned_tasks: List[str]
    performance_metrics: Dict[str, Any]
    
    def to_dict(self):
        return asdict(self)

class VMOrchestrator:
    """Orchestrates multiple browser VM instances"""
    
    def __init__(self, workspace_path: str = "/home/b/teamai/ai-scraper-vm"):
        self.workspace_path = Path(workspace_path)
        self.browser_vm_template_path = self.workspace_path / "browser-vm-template"
        self.vm_instances_path = self.workspace_path / "vm-instances"
        
        # Docker client
        self.docker_client = docker.from_env()
        
        # VM management
        self.active_vms: Dict[str, BrowserVMInstance] = {}
        self.vm_counter = 1
        self.max_vms = 10
        
        # Port ranges
        self.base_mqtt_port = 1884
        self.base_chrome_debug_port = 9223
        self.base_vnc_port = 5901
        
        # Configuration
        self.docker_network = "ai-scraper-network"
        self.vm_image_name = "ai-scraper-browser-vm"
        
        logger.info(f"🔧 VM Orchestrator initialized - Workspace: {workspace_path}")
    
    async def initialize(self):
        """Initialize the orchestration system"""
        try:
            logger.info("🔄 Initializing VM Orchestration System...")
            
            # Create VM instances directory
            self.vm_instances_path.mkdir(exist_ok=True)
            
            # Setup Docker network
            await self.setup_docker_network()
            
            # Build browser VM image
            await self.build_browser_vm_image()
            
            # Start health monitoring
            asyncio.create_task(self.health_monitor())
            
            # Start task scheduler
            asyncio.create_task(self.task_scheduler())
            
            logger.info("✅ VM Orchestration System ready")
            return True
            
        except Exception as e:
            logger.error(f"❌ Failed to initialize VM orchestrator: {e}")
            return False
    
    async def setup_docker_network(self):
        """Setup Docker network for VM communication"""
        try:
            # Check if network exists
            networks = self.docker_client.networks.list(names=[self.docker_network])
            
            if not networks:
                logger.info(f"🔧 Creating Docker network: {self.docker_network}")
                self.docker_client.networks.create(
                    self.docker_network,
                    driver="bridge",
                    options={"com.docker.network.bridge.enable_icc": "true"}
                )
                logger.info(f"✅ Docker network created: {self.docker_network}")
            else:
                logger.info(f"✅ Docker network exists: {self.docker_network}")
                
        except Exception as e:
            logger.error(f"❌ Failed to setup Docker network: {e}")
            raise
    
    async def build_browser_vm_image(self):
        """Build the browser VM Docker image"""
        try:
            logger.info(f"🔧 Building browser VM image: {self.vm_image_name}")
            
            # Check if image exists
            try:
                self.docker_client.images.get(self.vm_image_name)
                logger.info(f"✅ Browser VM image exists: {self.vm_image_name}")
                return
            except docker.errors.ImageNotFound:
                pass
            
            # Build the image
            dockerfile_path = self.browser_vm_template_path
            
            logger.info(f"🔨 Building Docker image from: {dockerfile_path}")
            image, build_logs = self.docker_client.images.build(
                path=str(dockerfile_path),
                tag=self.vm_image_name,
                rm=True,
                forcerm=True
            )
            
            # Log build output
            for log in build_logs:
                if 'stream' in log:
                    logger.debug(f"Docker build: {log['stream'].strip()}")
            
            logger.info(f"✅ Browser VM image built: {self.vm_image_name}")
            
        except Exception as e:
            logger.error(f"❌ Failed to build browser VM image: {e}")
            raise
    
    def generate_vm_id(self) -> str:
        """Generate unique VM ID with proper labeling"""
        vm_id = f"vm-browser-extension-{self.vm_counter}"
        self.vm_counter += 1
        return vm_id
    
    def allocate_ports(self, vm_id: str) -> Dict[str, int]:
        """Allocate unique ports for a VM instance"""
        vm_number = int(vm_id.split('-')[-1])
        
        return {
            'mqtt_port': self.base_mqtt_port + vm_number,
            'chrome_debug_port': self.base_chrome_debug_port + vm_number,
            'vnc_port': self.base_vnc_port + vm_number
        }
    
    async def create_vm_instance(self, task_requirements: Optional[Dict[str, Any]] = None) -> str:
        """Create a new browser VM instance"""
        try:
            if len(self.active_vms) >= self.max_vms:
                raise Exception(f"Maximum VM limit reached: {self.max_vms}")
            
            # Generate VM ID and allocate ports
            vm_id = self.generate_vm_id()
            ports = self.allocate_ports(vm_id)
            
            logger.info(f"🚀 Creating VM instance: {vm_id}")
            
            # Create VM instance directory
            vm_instance_path = self.vm_instances_path / vm_id
            vm_instance_path.mkdir(exist_ok=True)
            
            # Prepare environment variables
            env_vars = {
                'AI_SCRAPER_VM_ID': vm_id,
                'MQTT_BROKER_HOST': 'localhost',
                'MQTT_BROKER_PORT': str(ports['mqtt_port']),
                'CHROME_DEBUG_PORT': str(ports['chrome_debug_port']),
                'VNC_PORT': str(ports['vnc_port']),
                'VM_WORKSPACE': f'/workspace/{vm_id}'
            }
            
            # Container configuration
            container_config = {
                'image': self.vm_image_name,
                'name': vm_id,
                'environment': env_vars,
                'ports': {
                    f"{ports['mqtt_port']}/tcp": ports['mqtt_port'],
                    f"{ports['chrome_debug_port']}/tcp": ports['chrome_debug_port'],
                    f"{ports['vnc_port']}/tcp": ports['vnc_port']
                },
                'volumes': {
                    str(vm_instance_path): {'bind': f'/workspace/{vm_id}', 'mode': 'rw'}
                },
                'network': self.docker_network,
                'detach': True,
                'remove': False,
                'mem_limit': '2g',
                'cpu_count': 2,
                'shm_size': '2g'  # Increase shared memory for Chrome
            }
            
            # Start container
            container = self.docker_client.containers.run(**container_config)
            
            # Create VM instance record
            vm_instance = BrowserVMInstance(
                vm_id=vm_id,
                container_id=container.id,
                status='starting',
                created_at=time.time(),
                mqtt_port=ports['mqtt_port'],
                chrome_debug_port=ports['chrome_debug_port'],
                vnc_port=ports['vnc_port'],
                assigned_tasks=[],
                performance_metrics={}
            )
            
            self.active_vms[vm_id] = vm_instance
            
            # Save VM instance info
            vm_info_file = vm_instance_path / 'vm_info.json'
            with open(vm_info_file, 'w') as f:
                json.dump(vm_instance.to_dict(), f, indent=2)
            
            logger.info(f"✅ VM instance created: {vm_id} (Container: {container.id[:12]})")
            
            # Wait for VM to be ready
            asyncio.create_task(self.wait_for_vm_ready(vm_id))
            
            return vm_id
            
        except Exception as e:
            logger.error(f"❌ Failed to create VM instance: {e}")
            raise
    
    async def wait_for_vm_ready(self, vm_id: str, timeout: int = 120):
        """Wait for VM instance to be ready"""
        start_time = time.time()
        vm_instance = self.active_vms.get(vm_id)
        
        if not vm_instance:
            logger.error(f"VM instance not found: {vm_id}")
            return
        
        logger.info(f"⏳ Waiting for VM to be ready: {vm_id}")
        
        while time.time() - start_time < timeout:
            try:
                # Check container status
                container = self.docker_client.containers.get(vm_instance.container_id)
                
                if container.status == 'running':
                    # TODO: Check if VM agent is responding
                    # This would involve checking MQTT connectivity or HTTP health endpoint
                    
                    vm_instance.status = 'ready'
                    logger.info(f"✅ VM ready: {vm_id}")
                    return
                elif container.status in ['exited', 'dead']:
                    vm_instance.status = 'failed'
                    logger.error(f"❌ VM failed to start: {vm_id} - Container status: {container.status}")
                    return
                
            except Exception as e:
                logger.error(f"Error checking VM status {vm_id}: {e}")
            
            await asyncio.sleep(5)
        
        # Timeout
        vm_instance.status = 'timeout'
        logger.error(f"⏰ VM startup timeout: {vm_id}")
    
    async def destroy_vm_instance(self, vm_id: str):
        """Destroy a VM instance"""
        try:
            vm_instance = self.active_vms.get(vm_id)
            if not vm_instance:
                logger.warning(f"VM instance not found: {vm_id}")
                return
            
            logger.info(f"🗑️ Destroying VM instance: {vm_id}")
            
            # Stop and remove container
            try:
                container = self.docker_client.containers.get(vm_instance.container_id)
                container.stop(timeout=10)
                container.remove()
                logger.info(f"✅ Container removed: {vm_instance.container_id[:12]}")
            except Exception as e:
                logger.error(f"Error removing container: {e}")
            
            # Clean up VM record
            del self.active_vms[vm_id]
            
            logger.info(f"✅ VM instance destroyed: {vm_id}")
            
        except Exception as e:
            logger.error(f"❌ Failed to destroy VM instance {vm_id}: {e}")
    
    async def list_vm_instances(self) -> List[Dict[str, Any]]:
        """List all active VM instances"""
        return [vm.to_dict() for vm in self.active_vms.values()]
    
    async def get_vm_status(self, vm_id: str) -> Optional[Dict[str, Any]]:
        """Get status of a specific VM instance"""
        vm_instance = self.active_vms.get(vm_id)
        if vm_instance:
            return vm_instance.to_dict()
        return None
    
    async def assign_task_to_vm(self, task: Dict[str, Any]) -> str:
        """Assign a task to the best available VM"""
        try:
            # Find best available VM
            available_vms = [
                vm for vm in self.active_vms.values()
                if vm.status == 'ready' and len(vm.assigned_tasks) < 3
            ]
            
            if not available_vms:
                # Create a new VM if under limit
                if len(self.active_vms) < self.max_vms:
                    vm_id = await self.create_vm_instance()
                    # Wait briefly for VM to be ready
                    await asyncio.sleep(5)
                    vm_instance = self.active_vms.get(vm_id)
                    if vm_instance and vm_instance.status == 'ready':
                        available_vms = [vm_instance]
                
                if not available_vms:
                    raise Exception("No available VMs and cannot create new ones")
            
            # Select VM with least load
            selected_vm = min(available_vms, key=lambda vm: len(vm.assigned_tasks))
            
            # Assign task
            task_id = task.get('id', f'task_{uuid.uuid4().hex[:8]}')
            selected_vm.assigned_tasks.append(task_id)
            
            logger.info(f"📋 Task {task_id} assigned to VM: {selected_vm.vm_id}")
            
            return selected_vm.vm_id
            
        except Exception as e:
            logger.error(f"❌ Failed to assign task: {e}")
            raise
    
    async def health_monitor(self):
        """Monitor health of all VM instances"""
        while True:
            try:
                logger.debug(f"🏥 Health check - Active VMs: {len(self.active_vms)}")
                
                for vm_id, vm_instance in list(self.active_vms.items()):
                    try:
                        # Check container status
                        container = self.docker_client.containers.get(vm_instance.container_id)
                        
                        if container.status != 'running':
                            logger.warning(f"⚠️ VM unhealthy: {vm_id} - Status: {container.status}")
                            vm_instance.status = 'unhealthy'
                            
                            # TODO: Attempt recovery or destroy
                        
                    except docker.errors.NotFound:
                        logger.error(f"❌ VM container not found: {vm_id}")
                        del self.active_vms[vm_id]
                    except Exception as e:
                        logger.error(f"Error checking VM {vm_id}: {e}")
                
                await asyncio.sleep(30)  # Health check every 30 seconds
                
            except Exception as e:
                logger.error(f"Health monitor error: {e}")
                await asyncio.sleep(10)
    
    async def task_scheduler(self):
        """Schedule and manage tasks across VMs"""
        while True:
            try:
                # Task scheduling logic would go here
                # For now, just maintain the event loop
                await asyncio.sleep(5)
                
            except Exception as e:
                logger.error(f"Task scheduler error: {e}")
                await asyncio.sleep(10)
    
    async def scale_vms(self, target_count: int):
        """Scale VM instances to target count"""
        current_count = len(self.active_vms)
        
        if target_count > current_count:
            # Scale up
            for _ in range(target_count - current_count):
                await self.create_vm_instance()
        elif target_count < current_count:
            # Scale down
            vms_to_remove = list(self.active_vms.keys())[:current_count - target_count]
            for vm_id in vms_to_remove:
                await self.destroy_vm_instance(vm_id)
    
    async def shutdown(self):
        """Graceful shutdown of all VMs"""
        logger.info("🛑 Shutting down VM Orchestrator...")
        
        # Destroy all VMs
        for vm_id in list(self.active_vms.keys()):
            await self.destroy_vm_instance(vm_id)
        
        logger.info("✅ VM Orchestrator shutdown complete")

async def main():
    """Main entry point for testing"""
    orchestrator = VMOrchestrator()
    
    try:
        if await orchestrator.initialize():
            logger.info("🔄 VM Orchestrator running...")
            
            # Create a test VM
            vm_id = await orchestrator.create_vm_instance()
            logger.info(f"✅ Test VM created: {vm_id}")
            
            # List VMs
            vms = await orchestrator.list_vm_instances()
            logger.info(f"📋 Active VMs: {len(vms)}")
            
            # Keep running
            await asyncio.sleep(300)  # Run for 5 minutes
            
        else:
            logger.error("❌ Failed to initialize VM Orchestrator")
            
    except KeyboardInterrupt:
        logger.info("🛑 Received shutdown signal")
    except Exception as e:
        logger.error(f"❌ Orchestrator error: {e}")
    finally:
        await orchestrator.shutdown()

if __name__ == "__main__":
    asyncio.run(main())