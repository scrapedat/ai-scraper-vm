#!/usr/bin/env python3
"""
AI Scraper VM Demo
Demonstrates the nested VM architecture with labeled browser instances
"""
import asyncio
import logging
import sys
import time
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

from src.vm_orchestrator import VMOrchestrator
from src.orchestrator import AIScraperOrchestrator

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

async def demo_vm_orchestration():
    """Demonstrate VM orchestration capabilities"""
    logger.info("🎭 Starting AI Scraper VM Orchestration Demo")
    
    try:
        # Initialize VM orchestrator
        vm_orchestrator = VMOrchestrator()
        
        if not await vm_orchestrator.initialize():
            logger.error("❌ Failed to initialize VM orchestrator")
            return
        
        logger.info("✅ VM Orchestrator initialized")
        
        # Create multiple VM instances with labeled folders
        logger.info("🚀 Creating multiple labeled VM instances...")
        
        vm_instances = []
        for i in range(3):
            try:
                vm_id = await vm_orchestrator.create_vm_instance()
                vm_instances.append(vm_id)
                logger.info(f"✅ Created VM: {vm_id}")
                
                # Wait between creations to avoid resource conflicts
                await asyncio.sleep(5)
                
            except Exception as e:
                logger.error(f"❌ Failed to create VM {i+1}: {e}")
        
        # List all VM instances
        logger.info("📋 Listing all VM instances...")
        active_vms = await vm_orchestrator.list_vm_instances()
        
        for vm in active_vms:
            logger.info(f"🖥️ VM: {vm['vm_id']} | Status: {vm['status']} | "
                       f"Ports: MQTT={vm['mqtt_port']}, Chrome={vm['chrome_debug_port']}, VNC={vm['vnc_port']}")
        
        # Demonstrate task assignment
        logger.info("📋 Demonstrating task assignment...")
        
        test_tasks = [
            {
                'id': 'task_001',
                'url': 'https://httpbin.org/',
                'description': 'Scrape httpbin.org'
            },
            {
                'id': 'task_002', 
                'url': 'https://example.com/',
                'description': 'Scrape example.com'
            },
            {
                'id': 'task_003',
                'url': 'https://httpbin.org/json',
                'description': 'Scrape JSON endpoint'
            }
        ]
        
        for task in test_tasks:
            try:
                assigned_vm = await vm_orchestrator.assign_task_to_vm(task)
                logger.info(f"📋 Task {task['id']} assigned to VM: {assigned_vm}")
            except Exception as e:
                logger.error(f"❌ Failed to assign task {task['id']}: {e}")
        
        # Show VM status after task assignment
        logger.info("📊 VM status after task assignment:")
        active_vms = await vm_orchestrator.list_vm_instances()
        
        for vm in active_vms:
            task_count = len(vm['assigned_tasks'])
            logger.info(f"🖥️ VM: {vm['vm_id']} | Tasks: {task_count} | Status: {vm['status']}")
        
        # Wait to observe running VMs
        logger.info("⏳ Observing VMs for 60 seconds...")
        await asyncio.sleep(60)
        
        # Demonstrate scaling
        logger.info("📈 Demonstrating VM scaling...")
        await vm_orchestrator.scale_vms(5)  # Scale up to 5 VMs
        
        await asyncio.sleep(10)
        
        active_vms = await vm_orchestrator.list_vm_instances()
        logger.info(f"📊 After scaling up: {len(active_vms)} VMs")
        
        await asyncio.sleep(10)
        
        await vm_orchestrator.scale_vms(2)  # Scale down to 2 VMs
        
        await asyncio.sleep(10)
        
        active_vms = await vm_orchestrator.list_vm_instances()
        logger.info(f"📊 After scaling down: {len(active_vms)} VMs")
        
        # Final status
        logger.info("📊 Final VM status:")
        for vm in await vm_orchestrator.list_vm_instances():
            logger.info(f"🖥️ VM: {vm['vm_id']} | Status: {vm['status']}")
        
    except Exception as e:
        logger.error(f"❌ Demo failed: {e}")
        
    finally:
        # Cleanup
        logger.info("🧹 Cleaning up demo VMs...")
        if 'vm_orchestrator' in locals():
            await vm_orchestrator.shutdown()

async def demo_full_orchestrator():
    """Demonstrate the full AI Scraper orchestrator"""
    logger.info("🎭 Starting Full AI Scraper Orchestrator Demo")
    
    try:
        # Initialize full orchestrator
        orchestrator = AIScraperOrchestrator()
        
        # Override running flag for demo
        orchestrator.running = True
        
        if not await orchestrator.initialize():
            logger.error("❌ Failed to initialize full orchestrator")
            return
        
        logger.info("✅ Full Orchestrator initialized")
        
        # Submit test tasks
        test_tasks = [
            {
                'url': 'https://httpbin.org/',
                'selectors': {'title': 'title', 'headers': 'h1, h2'},
                'description': 'Scrape httpbin.org for testing'
            },
            {
                'url': 'https://example.com/',
                'selectors': {'title': 'title', 'content': 'p'},
                'description': 'Scrape example.com'
            }
        ]
        
        task_ids = []
        for task in test_tasks:
            task_id = await orchestrator.submit_scraping_task(task)
            task_ids.append(task_id)
            logger.info(f"📋 Submitted task: {task_id}")
        
        # Monitor system status
        logger.info("📊 Monitoring system for 2 minutes...")
        for i in range(24):  # 2 minutes in 5-second intervals
            status = await orchestrator.get_system_status()
            
            logger.info(f"📊 Status - Queued: {status['tasks']['queued']}, "
                       f"Active: {status['tasks']['active']}, "
                       f"VMs: {status['vms']['ready']}/{status['vms']['total']}")
            
            await asyncio.sleep(5)
        
        # Final status
        final_status = await orchestrator.get_system_status()
        logger.info(f"📊 Final Status: {final_status}")
        
    except Exception as e:
        logger.error(f"❌ Full orchestrator demo failed: {e}")
        
    finally:
        # Cleanup
        logger.info("🧹 Cleaning up orchestrator...")
        if 'orchestrator' in locals():
            await orchestrator.cleanup()

async def main():
    """Main demo entry point"""
    logger.info("🎬 AI Scraper VM Demonstration Starting")
    
    print("""
🤖 AI Scraper VM Architecture Demo
==================================

This demo will showcase:
1. VM Orchestration with labeled instances (vm-browser-extension-1, vm-browser-extension-2, etc.)
2. Nested VM architecture with Docker containers
3. MQTT communication between VMs
4. Task assignment and load balancing
5. Auto-scaling capabilities
6. Chrome extension integration
7. Complete system coordination

Choose demo mode:
1. VM Orchestration only (faster, shows VM management)
2. Full System Demo (complete integration, requires Docker)
    """)
    
    try:
        choice = input("Enter choice (1 or 2): ").strip()
        
        if choice == "1":
            await demo_vm_orchestration()
        elif choice == "2":
            await demo_full_orchestrator()
        else:
            logger.info("Invalid choice. Running VM Orchestration demo...")
            await demo_vm_orchestration()
            
    except KeyboardInterrupt:
        logger.info("🛑 Demo interrupted by user")
    except Exception as e:
        logger.error(f"❌ Demo failed: {e}")
    
    logger.info("🎬 Demo completed")

if __name__ == "__main__":
    asyncio.run(main())