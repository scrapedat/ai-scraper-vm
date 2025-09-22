#!/usr/bin/env python3
"""
AI Scraper VM - Docker System Validation
Comprehensive testing of the Docker-based VM orchestration system
"""
import asyncio
import docker
import json
import logging
import os
import sys
import time
from pathlib import Path

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class DockerSystemValidator:
    """Validates the complete Docker-based AI Scraper VM system"""
    
    def __init__(self):
        self.docker_client = None
        self.validation_results = {}
        self.workspace_path = Path(__file__).parent
        
    async def validate_prerequisites(self):
        """Validate system prerequisites"""
        logger.info("🔍 Validating system prerequisites...")
        
        results = {
            'docker_available': False,
            'docker_running': False,
            'python_version': sys.version,
            'workspace_structure': False,
            'dependencies': {}
        }
        
        try:
            # Check Docker availability
            self.docker_client = docker.from_env()
            results['docker_available'] = True
            logger.info("✅ Docker client available")
            
            # Check Docker daemon
            self.docker_client.ping()
            results['docker_running'] = True
            logger.info("✅ Docker daemon running")
            
            # Check workspace structure
            required_paths = [
                'src/vm_orchestrator.py',
                'src/orchestrator.py',
                'browser-vm-template/Dockerfile',
                'extension/ai-scraper-extension/manifest.json',
                'vm-instances'
            ]
            
            all_paths_exist = True
            for path in required_paths:
                full_path = self.workspace_path / path
                if full_path.exists():
                    logger.info(f"✅ Found: {path}")
                else:
                    logger.error(f"❌ Missing: {path}")
                    all_paths_exist = False
            
            results['workspace_structure'] = all_paths_exist
            
            # Check Python dependencies
            try:
                import docker as docker_module
                results['dependencies']['docker'] = True
                logger.info("✅ Docker Python library available")
            except ImportError:
                results['dependencies']['docker'] = False
                logger.error("❌ Docker Python library missing")
            
            try:
                import asyncio
                results['dependencies']['asyncio'] = True
                logger.info("✅ Asyncio available")
            except ImportError:
                results['dependencies']['asyncio'] = False
                logger.error("❌ Asyncio missing")
            
        except Exception as e:
            logger.error(f"❌ Prerequisites validation failed: {e}")
            results['error'] = str(e)
        
        self.validation_results['prerequisites'] = results
        return results
    
    async def validate_docker_image_build(self):
        """Validate Docker image can be built"""
        logger.info("🔨 Validating Docker image build...")
        
        results = {
            'build_successful': False,
            'image_name': 'ai-scraper-browser-vm',
            'build_time': 0,
            'image_size': 0,
            'layers': 0
        }
        
        try:
            start_time = time.time()
            
            # Build the browser VM image
            dockerfile_path = self.workspace_path / 'browser-vm-template'
            
            logger.info(f"🔨 Building image from: {dockerfile_path}")
            
            # Check if Dockerfile exists
            if not (dockerfile_path / 'Dockerfile').exists():
                raise Exception(f"Dockerfile not found at {dockerfile_path}")
            
            image, build_logs = self.docker_client.images.build(
                path=str(dockerfile_path),
                tag=results['image_name'],
                rm=True,
                forcerm=True
            )
            
            build_time = time.time() - start_time
            results['build_time'] = round(build_time, 2)
            results['build_successful'] = True
            
            # Get image details
            image_details = self.docker_client.api.inspect_image(image.id)
            results['image_size'] = round(image_details['Size'] / (1024*1024), 2)  # MB
            results['layers'] = len(image_details['RootFS']['Layers'])
            
            logger.info(f"✅ Image built successfully in {build_time:.2f}s")
            logger.info(f"📊 Image size: {results['image_size']} MB, Layers: {results['layers']}")
            
            # Log some build output
            build_output = []
            for log in build_logs:
                if 'stream' in log:
                    build_output.append(log['stream'].strip())
            
            results['build_logs'] = build_output[-10:]  # Last 10 lines
            
        except Exception as e:
            logger.error(f"❌ Image build failed: {e}")
            results['error'] = str(e)
        
        self.validation_results['image_build'] = results
        return results
    
    async def validate_container_creation(self):
        """Validate container can be created and started"""
        logger.info("🚀 Validating container creation...")
        
        results = {
            'container_created': False,
            'container_started': False,
            'container_healthy': False,
            'ports_allocated': {},
            'environment_vars': {},
            'container_id': None
        }
        
        try:
            # Test container configuration
            test_vm_id = 'vm-browser-extension-test'
            ports = {
                'mqtt_port': 1885,
                'chrome_debug_port': 9224,
                'vnc_port': 5902
            }
            
            env_vars = {
                'AI_SCRAPER_VM_ID': test_vm_id,
                'MQTT_BROKER_HOST': 'localhost',
                'MQTT_BROKER_PORT': str(ports['mqtt_port']),
                'CHROME_DEBUG_PORT': str(ports['chrome_debug_port']),
                'VNC_PORT': str(ports['vnc_port'])
            }
            
            # Create test instance directory
            vm_instance_path = self.workspace_path / 'vm-instances' / test_vm_id
            vm_instance_path.mkdir(exist_ok=True)
            
            container_config = {
                'image': 'ai-scraper-browser-vm',
                'name': test_vm_id,
                'environment': env_vars,
                'ports': {
                    f"{ports['mqtt_port']}/tcp": ports['mqtt_port'],
                    f"{ports['chrome_debug_port']}/tcp": ports['chrome_debug_port'],
                    f"{ports['vnc_port']}/tcp": ports['vnc_port']
                },
                'volumes': {
                    str(vm_instance_path): {'bind': f'/workspace/{test_vm_id}', 'mode': 'rw'}
                },
                'detach': True,
                'remove': False,
                'mem_limit': '1g',
                'cpu_count': 1,
                'shm_size': '1g'
            }
            
            # Create and start container
            container = self.docker_client.containers.run(**container_config)
            results['container_created'] = True
            results['container_id'] = container.id
            results['ports_allocated'] = ports
            results['environment_vars'] = env_vars
            
            logger.info(f"✅ Container created: {container.id[:12]}")
            
            # Wait for container to start
            await asyncio.sleep(5)
            
            # Check container status
            container.reload()
            if container.status == 'running':
                results['container_started'] = True
                logger.info("✅ Container started successfully")
                
                # Wait a bit more for services to initialize
                await asyncio.sleep(10)
                
                # Check if container is still healthy
                container.reload()
                if container.status == 'running':
                    results['container_healthy'] = True
                    logger.info("✅ Container appears healthy")
                else:
                    logger.warning(f"⚠️ Container status: {container.status}")
            else:
                logger.error(f"❌ Container failed to start: {container.status}")
            
            # Get container logs
            logs = container.logs(tail=50).decode('utf-8')
            results['container_logs'] = logs.split('\n')[-20:]  # Last 20 lines
            
            # Cleanup
            try:
                container.stop(timeout=10)
                container.remove()
                logger.info("🧹 Test container cleaned up")
            except Exception as cleanup_error:
                logger.warning(f"Cleanup warning: {cleanup_error}")
                
        except Exception as e:
            logger.error(f"❌ Container validation failed: {e}")
            results['error'] = str(e)
        
        self.validation_results['container'] = results
        return results
    
    async def validate_vm_orchestrator(self):
        """Validate VM orchestrator functionality"""
        logger.info("🎯 Validating VM orchestrator...")
        
        results = {
            'orchestrator_initialized': False,
            'vm_creation': False,
            'vm_listing': False,
            'vm_destruction': False,
            'created_vms': []
        }
        
        try:
            # Import and test the VM orchestrator
            sys.path.insert(0, str(self.workspace_path / 'src'))
            from vm_orchestrator import VMOrchestrator
            
            orchestrator = VMOrchestrator(str(self.workspace_path))
            
            # Initialize orchestrator
            if await orchestrator.initialize():
                results['orchestrator_initialized'] = True
                logger.info("✅ VM Orchestrator initialized")
                
                # Test VM creation
                try:
                    vm_id = await orchestrator.create_vm_instance()
                    results['created_vms'].append(vm_id)
                    results['vm_creation'] = True
                    logger.info(f"✅ VM created: {vm_id}")
                    
                    # Wait for VM to initialize
                    await asyncio.sleep(15)
                    
                    # Test VM listing
                    vms = await orchestrator.list_vm_instances()
                    if vms and len(vms) > 0:
                        results['vm_listing'] = True
                        logger.info(f"✅ VM listing works: {len(vms)} VMs found")
                        
                        # Log VM details
                        for vm in vms:
                            logger.info(f"📋 VM: {vm['vm_id']} | Status: {vm['status']}")
                    
                    # Test VM destruction
                    await orchestrator.destroy_vm_instance(vm_id)
                    results['vm_destruction'] = True
                    logger.info(f"✅ VM destroyed: {vm_id}")
                    
                except Exception as vm_error:
                    logger.error(f"❌ VM operations failed: {vm_error}")
                    results['vm_error'] = str(vm_error)
                
                # Cleanup orchestrator
                await orchestrator.shutdown()
                
            else:
                logger.error("❌ VM Orchestrator failed to initialize")
                
        except Exception as e:
            logger.error(f"❌ VM Orchestrator validation failed: {e}")
            results['error'] = str(e)
        
        self.validation_results['vm_orchestrator'] = results
        return results
    
    async def validate_extension_files(self):
        """Validate Chrome extension files"""
        logger.info("🌐 Validating Chrome extension...")
        
        results = {
            'extension_structure': False,
            'manifest_valid': False,
            'files_present': {},
            'manifest_content': {}
        }
        
        try:
            extension_path = self.workspace_path / 'extension' / 'ai-scraper-extension'
            
            # Check required files
            required_files = [
                'manifest.json',
                'background.js', 
                'content-script.js',
                'inject.js',
                'popup.html',
                'popup.js'
            ]
            
            all_files_present = True
            for file_name in required_files:
                file_path = extension_path / file_name
                if file_path.exists():
                    results['files_present'][file_name] = True
                    logger.info(f"✅ Extension file: {file_name}")
                else:
                    results['files_present'][file_name] = False
                    all_files_present = False
                    logger.error(f"❌ Missing extension file: {file_name}")
            
            results['extension_structure'] = all_files_present
            
            # Validate manifest.json
            manifest_path = extension_path / 'manifest.json'
            if manifest_path.exists():
                try:
                    with open(manifest_path, 'r') as f:
                        manifest_data = json.load(f)
                    
                    results['manifest_content'] = manifest_data
                    results['manifest_valid'] = True
                    
                    logger.info(f"✅ Manifest valid - Version: {manifest_data.get('manifest_version')}")
                    logger.info(f"📋 Extension name: {manifest_data.get('name')}")
                    
                except Exception as manifest_error:
                    logger.error(f"❌ Manifest validation failed: {manifest_error}")
                    results['manifest_error'] = str(manifest_error)
            
        except Exception as e:
            logger.error(f"❌ Extension validation failed: {e}")
            results['error'] = str(e)
        
        self.validation_results['extension'] = results
        return results
    
    async def generate_validation_report(self):
        """Generate comprehensive validation report"""
        logger.info("📊 Generating validation report...")
        
        print("""
🤖 AI SCRAPER VM - DOCKER SYSTEM VALIDATION REPORT
==================================================
        """)
        
        # Prerequisites
        prereq = self.validation_results.get('prerequisites', {})
        print("🔍 PREREQUISITES:")
        print(f"   Docker Available: {'✅' if prereq.get('docker_available') else '❌'}")
        print(f"   Docker Running: {'✅' if prereq.get('docker_running') else '❌'}")
        print(f"   Workspace Structure: {'✅' if prereq.get('workspace_structure') else '❌'}")
        print(f"   Python Version: {prereq.get('python_version', 'Unknown')}")
        
        # Image Build
        build = self.validation_results.get('image_build', {})
        print(f"\n🔨 DOCKER IMAGE BUILD:")
        print(f"   Build Successful: {'✅' if build.get('build_successful') else '❌'}")
        if build.get('build_successful'):
            print(f"   Build Time: {build.get('build_time', 0)}s")
            print(f"   Image Size: {build.get('image_size', 0)} MB")
            print(f"   Layers: {build.get('layers', 0)}")
        
        # Container
        container = self.validation_results.get('container', {})
        print(f"\n🚀 CONTAINER VALIDATION:")
        print(f"   Container Created: {'✅' if container.get('container_created') else '❌'}")
        print(f"   Container Started: {'✅' if container.get('container_started') else '❌'}")
        print(f"   Container Healthy: {'✅' if container.get('container_healthy') else '❌'}")
        if container.get('ports_allocated'):
            ports = container['ports_allocated']
            print(f"   Ports: MQTT={ports.get('mqtt_port')}, Chrome={ports.get('chrome_debug_port')}, VNC={ports.get('vnc_port')}")
        
        # VM Orchestrator
        vm_orch = self.validation_results.get('vm_orchestrator', {})
        print(f"\n🎯 VM ORCHESTRATOR:")
        print(f"   Initialized: {'✅' if vm_orch.get('orchestrator_initialized') else '❌'}")
        print(f"   VM Creation: {'✅' if vm_orch.get('vm_creation') else '❌'}")
        print(f"   VM Listing: {'✅' if vm_orch.get('vm_listing') else '❌'}")
        print(f"   VM Destruction: {'✅' if vm_orch.get('vm_destruction') else '❌'}")
        if vm_orch.get('created_vms'):
            print(f"   Test VMs: {', '.join(vm_orch['created_vms'])}")
        
        # Extension
        ext = self.validation_results.get('extension', {})
        print(f"\n🌐 CHROME EXTENSION:")
        print(f"   Extension Structure: {'✅' if ext.get('extension_structure') else '❌'}")
        print(f"   Manifest Valid: {'✅' if ext.get('manifest_valid') else '❌'}")
        if ext.get('manifest_content'):
            manifest = ext['manifest_content']
            print(f"   Name: {manifest.get('name')}")
            print(f"   Version: {manifest.get('version')}")
            print(f"   Manifest Version: {manifest.get('manifest_version')}")
        
        # Overall Assessment
        print(f"\n🎉 OVERALL ASSESSMENT:")
        
        critical_checks = [
            prereq.get('docker_running', False),
            prereq.get('workspace_structure', False),
            build.get('build_successful', False),
            container.get('container_healthy', False),
            vm_orch.get('vm_creation', False),
            ext.get('extension_structure', False)
        ]
        
        passed_checks = sum(critical_checks)
        total_checks = len(critical_checks)
        
        print(f"   Passed: {passed_checks}/{total_checks} critical checks")
        
        if passed_checks == total_checks:
            print("   Status: 🎉 SYSTEM FULLY VALIDATED")
            print("   Ready for: ✅ Production deployment")
        elif passed_checks >= total_checks * 0.8:
            print("   Status: ⚠️ MOSTLY WORKING (minor issues)")
            print("   Action: 🔧 Address remaining issues")
        else:
            print("   Status: ❌ SIGNIFICANT ISSUES")
            print("   Action: 🚨 Fix critical problems before deployment")
        
        print(f"\n📋 NEXT STEPS:")
        if passed_checks == total_checks:
            print("   1. Run demo.py to test full workflow")
            print("   2. Deploy to production environment")
            print("   3. Set up monitoring and alerting")
        else:
            print("   1. Review error logs above")
            print("   2. Fix identified issues")
            print("   3. Re-run validation")
        
        return passed_checks, total_checks

async def main():
    """Main validation function"""
    validator = DockerSystemValidator()
    
    try:
        logger.info("🚀 Starting Docker system validation...")
        
        # Run all validation steps
        await validator.validate_prerequisites()
        await validator.validate_extension_files()
        await validator.validate_docker_image_build()
        await validator.validate_container_creation()
        await validator.validate_vm_orchestrator()
        
        # Generate report
        passed, total = await validator.generate_validation_report()
        
        # Exit with appropriate code
        if passed == total:
            logger.info("🎉 All validations passed!")
            sys.exit(0)
        else:
            logger.warning(f"⚠️ {total - passed} validations failed")
            sys.exit(1)
            
    except KeyboardInterrupt:
        logger.info("🛑 Validation interrupted by user")
        sys.exit(1)
    except Exception as e:
        logger.error(f"❌ Validation failed: {e}")
        sys.exit(1)

if __name__ == "__main__":
    asyncio.run(main())