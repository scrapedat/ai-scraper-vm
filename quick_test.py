#!/usr/bin/env python3
"""
Quick AI Scraper VM Validation - Test Core Components
"""
import os
import sys
import json
import subprocess
from pathlib import Path

def test_workspace_structure():
    """Test if all required files are present"""
    print("🔍 Testing workspace structure...")
    
    workspace = Path(__file__).parent
    required_files = [
        'src/vm_orchestrator.py',
        'src/orchestrator.py', 
        'src/ai_scraper.py',
        'src/mqtt_client.py',
        'browser-vm-template/Dockerfile',
        'extension/ai-scraper-extension/manifest.json',
        'vm-instances'
    ]
    
    all_present = True
    for file_path in required_files:
        full_path = workspace / file_path
        if full_path.exists():
            print(f"✅ {file_path}")
        else:
            print(f"❌ Missing: {file_path}")
            all_present = False
    
    return all_present

def test_extension_manifest():
    """Test Chrome extension manifest"""
    print("\n🌐 Testing Chrome extension...")
    
    try:
        manifest_path = Path(__file__).parent / 'extension' / 'ai-scraper-extension' / 'manifest.json'
        
        with open(manifest_path, 'r') as f:
            manifest = json.load(f)
        
        print(f"✅ Extension: {manifest.get('name')}")
        print(f"✅ Version: {manifest.get('version')}")
        print(f"✅ Manifest v{manifest.get('manifest_version')}")
        
        required_keys = ['manifest_version', 'name', 'version', 'background', 'content_scripts']
        missing_keys = [key for key in required_keys if key not in manifest]
        
        if missing_keys:
            print(f"❌ Missing manifest keys: {missing_keys}")
            return False
        
        return True
        
    except Exception as e:
        print(f"❌ Extension manifest error: {e}")
        return False

def test_docker_dockerfile():
    """Test if Dockerfile is valid"""
    print("\n🐳 Testing Docker configuration...")
    
    try:
        dockerfile_path = Path(__file__).parent / 'browser-vm-template' / 'Dockerfile'
        
        if not dockerfile_path.exists():
            print("❌ Dockerfile not found")
            return False
        
        with open(dockerfile_path, 'r') as f:
            dockerfile_content = f.read()
        
        # Check for key instructions
        required_instructions = ['FROM', 'RUN', 'COPY', 'CMD']
        for instruction in required_instructions:
            if instruction in dockerfile_content:
                print(f"✅ Dockerfile has {instruction}")
            else:
                print(f"❌ Dockerfile missing {instruction}")
                return False
        
        # Check file size
        size_mb = dockerfile_path.stat().st_size / 1024
        print(f"✅ Dockerfile size: {size_mb:.1f} KB")
        
        return True
        
    except Exception as e:
        print(f"❌ Dockerfile error: {e}")
        return False

def test_python_imports():
    """Test if Python modules can be imported"""
    print("\n🐍 Testing Python imports...")
    
    modules_to_test = [
        ('asyncio', 'Built-in async support'),
        ('json', 'JSON handling'),
        ('pathlib', 'Path handling'),
        ('docker', 'Docker Python client'),
        ('logging', 'Logging support')
    ]
    
    all_imports_ok = True
    for module_name, description in modules_to_test:
        try:
            __import__(module_name)
            print(f"✅ {module_name} - {description}")
        except ImportError:
            print(f"❌ {module_name} - {description} (MISSING)")
            all_imports_ok = False
    
    return all_imports_ok

def test_docker_access():
    """Test Docker access"""
    print("\n🐳 Testing Docker access...")
    
    try:
        # Test with regular docker command
        result = subprocess.run(['docker', 'info'], capture_output=True, text=True)
        if result.returncode == 0:
            print("✅ Docker accessible without sudo")
            return True
        else:
            # Test with sudo
            result = subprocess.run(['sudo', 'docker', 'info'], capture_output=True, text=True)
            if result.returncode == 0:
                print("✅ Docker accessible with sudo")
                print("💡 Note: Will need sudo for Docker commands")
                return True
            else:
                print("❌ Docker not accessible")
                return False
                
    except Exception as e:
        print(f"❌ Docker test error: {e}")
        return False

def main():
    """Run quick validation"""
    print("🚀 AI SCRAPER VM - QUICK VALIDATION")
    print("=" * 40)
    
    tests = [
        ("Workspace Structure", test_workspace_structure),
        ("Extension Manifest", test_extension_manifest), 
        ("Docker Configuration", test_docker_dockerfile),
        ("Python Imports", test_python_imports),
        ("Docker Access", test_docker_access)
    ]
    
    results = []
    for test_name, test_func in tests:
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"❌ {test_name} failed with error: {e}")
            results.append((test_name, False))
    
    # Summary
    print(f"\n📊 VALIDATION SUMMARY")
    print("=" * 25)
    
    passed = 0
    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{test_name}: {status}")
        if result:
            passed += 1
    
    total = len(results)
    print(f"\nResult: {passed}/{total} tests passed")
    
    if passed == total:
        print("\n🎉 ALL TESTS PASSED!")
        print("✅ Ready for Docker image build")
        print("✅ Ready for VM orchestration")
        print("\nNext steps:")
        print("1. sudo docker build -t ai-scraper-browser-vm browser-vm-template/")
        print("2. python3 validate_system.py (full validation)")
        return True
    else:
        print(f"\n⚠️ {total - passed} tests failed")
        print("❌ Fix issues before proceeding")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)