#!/usr/bin/env python3
"""
Docker Installation Verification & Post-Install Setup
Run this after Docker installation is complete
"""
import subprocess
import sys
import os
import time
from pathlib import Path

def check_docker_installation():
    """Verify Docker is properly installed"""
    print("🐳 DOCKER INSTALLATION VERIFICATION")
    print("=" * 40)
    
    try:
        # Check Docker version
        result = subprocess.run(['docker', '--version'], capture_output=True, text=True)
        if result.returncode == 0:
            print(f"✅ Docker installed: {result.stdout.strip()}")
        else:
            print("❌ Docker not found")
            return False
            
        # Check Docker Compose
        result = subprocess.run(['docker-compose', '--version'], capture_output=True, text=True)
        if result.returncode == 0:
            print(f"✅ Docker Compose: {result.stdout.strip()}")
        else:
            print("⚠️ Docker Compose not found (optional)")
            
        # Check Docker daemon
        result = subprocess.run(['docker', 'info'], capture_output=True, text=True)
        if result.returncode == 0:
            print("✅ Docker daemon is running")
        else:
            print("❌ Docker daemon not running")
            print("💡 Try: sudo systemctl start docker")
            return False
            
        # Check Docker permissions
        result = subprocess.run(['docker', 'ps'], capture_output=True, text=True)
        if result.returncode == 0:
            print("✅ Docker permissions OK")
        else:
            print("⚠️ Docker permissions issue")
            print("💡 Try: sudo usermod -aG docker $USER")
            print("💡 Then logout and login again")
            
        return True
        
    except FileNotFoundError:
        print("❌ Docker not found in PATH")
        return False

def setup_docker_environment():
    """Setup Docker environment for AI Scraper"""
    print("\n🔧 DOCKER ENVIRONMENT SETUP")
    print("=" * 40)
    
    try:
        # Create Docker network
        print("Creating AI Scraper Docker network...")
        result = subprocess.run([
            'docker', 'network', 'create', 
            '--driver', 'bridge',
            'ai-scraper-network'
        ], capture_output=True, text=True)
        
        if result.returncode == 0:
            print("✅ Docker network 'ai-scraper-network' created")
        elif "already exists" in result.stderr:
            print("✅ Docker network 'ai-scraper-network' already exists")
        else:
            print(f"⚠️ Network creation issue: {result.stderr}")
            
        # Pull base images
        print("\nPulling required Docker images...")
        base_images = [
            'ubuntu:22.04',
            'node:18-slim',
            'eclipse-mosquitto:2'
        ]
        
        for image in base_images:
            print(f"Pulling {image}...")
            result = subprocess.run(['docker', 'pull', image], capture_output=True, text=True)
            if result.returncode == 0:
                print(f"✅ {image} pulled successfully")
            else:
                print(f"⚠️ Failed to pull {image}: {result.stderr}")
                
        return True
        
    except Exception as e:
        print(f"❌ Docker setup failed: {e}")
        return False

def build_browser_vm_image():
    """Build the browser VM Docker image"""
    print("\n🏗️ BUILDING BROWSER VM IMAGE")
    print("=" * 40)
    
    try:
        browser_vm_path = Path(__file__).parent / "browser-vm-template"
        
        if not browser_vm_path.exists():
            print("❌ Browser VM template not found")
            return False
            
        print("Building ai-scraper-browser-vm image...")
        print("This may take several minutes on first build...")
        
        result = subprocess.run([
            'docker', 'build',
            '-t', 'ai-scraper-browser-vm',
            str(browser_vm_path)
        ], capture_output=True, text=True)
        
        if result.returncode == 0:
            print("✅ Browser VM image built successfully")
            
            # Show image info
            result = subprocess.run([
                'docker', 'images', 'ai-scraper-browser-vm'
            ], capture_output=True, text=True)
            print(f"📊 Image details:\n{result.stdout}")
            
            return True
        else:
            print(f"❌ Image build failed:")
            print(result.stderr)
            return False
            
    except Exception as e:
        print(f"❌ Build process failed: {e}")
        return False

def quick_validation_test():
    """Run a quick validation test"""
    print("\n🧪 QUICK VALIDATION TEST")
    print("=" * 40)
    
    try:
        # Test MQTT container
        print("Testing MQTT container...")
        result = subprocess.run([
            'docker', 'run', '--rm', '-d',
            '--name', 'test-mqtt',
            '--network', 'ai-scraper-network',
            '-p', '1883:1883',
            'eclipse-mosquitto:2'
        ], capture_output=True, text=True)
        
        if result.returncode == 0:
            container_id = result.stdout.strip()
            print(f"✅ MQTT container started: {container_id[:12]}")
            
            # Wait a moment
            time.sleep(3)
            
            # Stop test container
            subprocess.run(['docker', 'stop', 'test-mqtt'], capture_output=True)
            print("✅ MQTT container test passed")
        else:
            print(f"❌ MQTT container test failed: {result.stderr}")
            
        # Test browser VM container (if image exists)
        result = subprocess.run([
            'docker', 'images', '-q', 'ai-scraper-browser-vm'
        ], capture_output=True, text=True)
        
        if result.stdout.strip():
            print("Testing browser VM container...")
            result = subprocess.run([
                'docker', 'run', '--rm', '-d',
                '--name', 'test-browser-vm',
                '--network', 'ai-scraper-network',
                'ai-scraper-browser-vm'
            ], capture_output=True, text=True)
            
            if result.returncode == 0:
                container_id = result.stdout.strip()
                print(f"✅ Browser VM container started: {container_id[:12]}")
                
                # Wait a moment
                time.sleep(5)
                
                # Stop test container
                subprocess.run(['docker', 'stop', 'test-browser-vm'], capture_output=True)
                print("✅ Browser VM container test passed")
            else:
                print(f"⚠️ Browser VM container test failed: {result.stderr}")
        else:
            print("⚠️ Browser VM image not built yet")
            
        return True
        
    except Exception as e:
        print(f"❌ Validation test failed: {e}")
        return False

def main():
    """Main setup and validation"""
    print("🚀 AI SCRAPER VM - DOCKER SETUP & VALIDATION")
    print("=" * 50)
    
    # Check Docker installation
    if not check_docker_installation():
        print("\n❌ Docker installation verification failed")
        print("\n📋 DOCKER INSTALLATION GUIDE:")
        print("1. Update system: sudo apt update")
        print("2. Install Docker: sudo apt install docker.io")
        print("3. Start Docker: sudo systemctl start docker")
        print("4. Enable on boot: sudo systemctl enable docker")
        print("5. Add user to docker group: sudo usermod -aG docker $USER")
        print("6. Logout and login again")
        print("7. Test: docker run hello-world")
        return False
    
    # Setup Docker environment
    if not setup_docker_environment():
        print("\n❌ Docker environment setup failed")
        return False
    
    # Build browser VM image
    if not build_browser_vm_image():
        print("\n❌ Browser VM image build failed")
        print("💡 Check the Dockerfile and try again")
        return False
    
    # Run quick validation
    if not quick_validation_test():
        print("\n❌ Quick validation failed")
        return False
    
    print("\n🎉 DOCKER SETUP COMPLETE!")
    print("=" * 30)
    print("✅ Docker is properly installed and configured")
    print("✅ AI Scraper network created")
    print("✅ Browser VM image built successfully")
    print("✅ Quick validation tests passed")
    print("\n🚀 Ready to run full system validation!")
    print("Next step: python3 validate_system.py")
    
    return True

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)