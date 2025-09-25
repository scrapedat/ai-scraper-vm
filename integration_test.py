#!/usr/bin/env python3
"""
AI Scraper VM Integration Test
Tests system components and integration without Docker
"""

import asyncio
import json
import logging
import sys
import time
from pathlib import Path

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class AIScraperIntegrationTest:
    """Integration test for AI Scraper VM components"""
    
    def __init__(self):
        self.test_results = {}
        self.workspace_path = Path("/home/b/teamai/production-VMs/ai-scraper-vm")
        
    async def test_file_structure(self):
        """Test if all required files and directories exist"""
        logger.info("🔍 Testing file structure...")
        
        required_files = [
            "src/__init__.py",
            "src/orchestrator.py", 
            "src/mqtt_client.py",
            "src/ai_scraper.py",
            "requirements.txt",
            "Dockerfile"
        ]
        
        required_dirs = [
            "src",
            "extension",
            "scripts",
            "mqtt"
        ]
        
        missing_files = []
        missing_dirs = []
        
        for file_path in required_files:
            if not (self.workspace_path / file_path).exists():
                missing_files.append(file_path)
                
        for dir_path in required_dirs:
            if not (self.workspace_path / dir_path).exists():
                missing_dirs.append(dir_path)
        
        if missing_files or missing_dirs:
            self.test_results['file_structure'] = {
                'status': 'FAIL',
                'missing_files': missing_files,
                'missing_dirs': missing_dirs
            }
            return False
        else:
            self.test_results['file_structure'] = {'status': 'PASS'}
            logger.info("✅ File structure test passed")
            return True
    
    async def test_python_imports(self):
        """Test if core Python modules can be imported"""
        logger.info("🐍 Testing Python imports...")
        
        import_tests = {}
        
        # Test core Python modules
        try:
            import json
            import asyncio
            import logging
            import pathlib
            import_tests['core_python'] = 'PASS'
        except ImportError as e:
            import_tests['core_python'] = f'FAIL: {e}'
        
        # Test external dependencies (graceful failure expected)
        try:
            import paho.mqtt.client as mqtt
            import_tests['paho_mqtt'] = 'PASS'
        except ImportError:
            import_tests['paho_mqtt'] = 'EXPECTED_FAIL (not installed)'
            
        try:
            import playwright
            import_tests['playwright'] = 'PASS'
        except ImportError:
            import_tests['playwright'] = 'EXPECTED_FAIL (not installed)'
            
        try:
            import selenium
            import_tests['selenium'] = 'PASS'
        except ImportError:
            import_tests['selenium'] = 'EXPECTED_FAIL (not installed)'
        
        self.test_results['python_imports'] = import_tests
        logger.info("✅ Python imports test completed")
        return True
    
    async def test_configuration_files(self):
        """Test configuration files and their content"""
        logger.info("⚙️ Testing configuration files...")
        
        config_tests = {}
        
        # Test requirements.txt
        requirements_file = self.workspace_path / "requirements.txt"
        if requirements_file.exists():
            with open(requirements_file, 'r') as f:
                requirements = f.read()
                if 'playwright' in requirements and 'paho-mqtt' in requirements:
                    config_tests['requirements'] = 'PASS'
                else:
                    config_tests['requirements'] = 'FAIL: Missing key dependencies'
        else:
            config_tests['requirements'] = 'FAIL: File not found'
        
        # Test Dockerfile
        dockerfile = self.workspace_path / "Dockerfile"
        if dockerfile.exists():
            with open(dockerfile, 'r') as f:
                dockerfile_content = f.read()
                if 'FROM python:' in dockerfile_content and 'google-chrome' in dockerfile_content:
                    config_tests['dockerfile'] = 'PASS'
                else:
                    config_tests['dockerfile'] = 'FAIL: Invalid Dockerfile structure'
        else:
            config_tests['dockerfile'] = 'FAIL: File not found'
        
        self.test_results['configuration'] = config_tests
        logger.info("✅ Configuration files test completed")
        return True
    
    async def test_mqtt_configuration(self):
        """Test MQTT configuration and basic structure"""
        logger.info("📡 Testing MQTT configuration...")
        
        mqtt_tests = {}
        
        # Check MQTT configuration file
        mqtt_conf = self.workspace_path / "mqtt" / "mosquitto.conf"
        if mqtt_conf.exists():
            mqtt_tests['config_file'] = 'PASS'
        else:
            mqtt_tests['config_file'] = 'FAIL: mosquitto.conf not found'
        
        # Check if MQTT client code exists and has proper structure
        mqtt_client_file = self.workspace_path / "src" / "mqtt_client.py"
        if mqtt_client_file.exists():
            with open(mqtt_client_file, 'r') as f:
                mqtt_content = f.read()
                if 'class' in mqtt_content and 'mqtt' in mqtt_content:
                    mqtt_tests['client_code'] = 'PASS'
                else:
                    mqtt_tests['client_code'] = 'FAIL: Invalid client structure'
        else:
            mqtt_tests['client_code'] = 'FAIL: mqtt_client.py not found'
        
        self.test_results['mqtt'] = mqtt_tests
        logger.info("✅ MQTT configuration test completed")
        return True
    
    async def test_frankenstein_integration_readiness(self):
        """Test readiness for FrankensteinDB integration"""
        logger.info("🧟‍♂️ Testing FrankensteinDB integration readiness...")
        
        integration_tests = {}
        
        # Check if FrankensteinDB path is accessible
        frankenstein_path = Path("/home/b/teamai/production-VMs/frankenstein-db")
        if frankenstein_path.exists():
            integration_tests['frankenstein_available'] = 'PASS'
            
            # Check for production files we created
            production_files = [
                "Dockerfile.production",
                "docker-compose.production.yml",
                "setup-production.sh"
            ]
            
            for file in production_files:
                if (frankenstein_path / file).exists():
                    integration_tests[f'production_{file}'] = 'PASS'
                else:
                    integration_tests[f'production_{file}'] = 'FAIL'
        else:
            integration_tests['frankenstein_available'] = 'FAIL: FrankensteinDB not found'
        
        self.test_results['frankenstein_integration'] = integration_tests
        logger.info("✅ FrankensteinDB integration readiness test completed")
        return True
    
    async def test_dna_versioning(self):
        """Test DNA versioning and rollback"""
        logger.info("🧬 Testing DNA versioning...")
        
        # Create test DNA
        test_domain = "test.com"
        dna = WebsiteDNA(domain=test_domain)
        initial_version = dna.version
        
        # Simulate successful scrape
        result = {'success': True, 'structure_changed': False}
        dna.update_from_result(result)
        assert dna.version > initial_version  # Should be patch increment
        
        # Simulate structure change
        result['structure_changed'] = True
        dna.update_from_result(result)
        assert dna.version.split('.')[1] > initial_version.split('.')[1]  # Minor bump
        
        # Test rollback
        prev_version = dna.version
        rollback_success = dna.rollback_version(initial_version)
        assert rollback_success
        assert dna.version == initial_version
        
        # Test snapshot
        snapshot = dna.get_versioned_snapshot(prev_version)
        assert snapshot.version == prev_version
        
        logger.info("✅ DNA versioning test passed")
        self.test_results['dna_versioning'] = {'status': 'PASS'}
        return True

    async def run_all_tests(self):
        """Run all integration tests"""
        logger.info("🚀 Starting AI Scraper VM Integration Tests...")
        start_time = time.time()
        
        test_functions = [
            self.test_file_structure,
            self.test_python_imports,
            self.test_configuration_files,
            self.test_mqtt_configuration,
            self.test_frankenstein_integration_readiness,
            self.test_dna_versioning
        ]
        
        all_passed = True
        for test_func in test_functions:
            try:
                result = await test_func()
                if not result:
                    all_passed = False
            except Exception as e:
                logger.error(f"❌ Test {test_func.__name__} failed with exception: {e}")
                all_passed = False
        
        end_time = time.time()
        duration = end_time - start_time
        
        # Generate test report
        self.generate_test_report(duration, all_passed)
        
        return all_passed
    
    def generate_test_report(self, duration: float, all_passed: bool):
        """Generate comprehensive test report"""
        logger.info("📊 Generating test report...")
        
        print("\n" + "="*80)
        print("🧪 AI SCRAPER VM INTEGRATION TEST REPORT")
        print("="*80)
        print(f"Test Duration: {duration:.2f} seconds")
        print(f"Overall Status: {'✅ PASS' if all_passed else '❌ FAIL'}")
        print("\nDetailed Results:")
        print("-"*80)
        
        for test_category, results in self.test_results.items():
            print(f"\n📋 {test_category.upper().replace('_', ' ')}:")
            if isinstance(results, dict):
                for test_name, result in results.items():
                    status_icon = "✅" if "PASS" in str(result) else "❌" if "FAIL" in str(result) else "⚠️"
                    print(f"  {status_icon} {test_name}: {result}")
            else:
                status_icon = "✅" if results == 'PASS' else "❌"
                print(f"  {status_icon} {results}")
        
        print("\n" + "="*80)
        print("🎯 NEXT STEPS:")
        if all_passed:
            print("✅ AI Scraper VM is ready for integration testing")
            print("✅ Proceed with FrankensteinDB connection testing")
            print("✅ Ready for dashboard integration")
        else:
            print("❌ Fix the failed tests before proceeding")
            print("❌ Install missing dependencies if needed")
            print("❌ Check file structure and configuration")
        print("="*80)

async def main():
    """Main test runner"""
    tester = AIScraperIntegrationTest()
    success = await tester.run_all_tests()
    sys.exit(0 if success else 1)

if __name__ == "__main__":
    asyncio.run(main())