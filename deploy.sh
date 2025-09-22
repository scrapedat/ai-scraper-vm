#!/bin/bash

# 🚀 AI Scraper VM - Production Deployment Script
# =================================================

set -e

echo "🤖 AI Scraper VM - Production Deployment"
echo "========================================"

# Configuration
PROJECT_DIR="$(pwd)"
DOCKER_IMAGE="ai-scraper-browser-vm"
DOCKER_NETWORK="ai-scraper-network"
VENV_DIR=".venv"

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

log_info() {
    echo -e "${BLUE}ℹ️  $1${NC}"
}

log_success() {
    echo -e "${GREEN}✅ $1${NC}"
}

log_warning() {
    echo -e "${YELLOW}⚠️  $1${NC}"
}

log_error() {
    echo -e "${RED}❌ $1${NC}"
}

# Check prerequisites
check_prerequisites() {
    log_info "Checking prerequisites..."
    
    # Check Docker
    if ! command -v docker &> /dev/null; then
        log_error "Docker is not installed"
        exit 1
    fi
    log_success "Docker is available"
    
    # Check Docker daemon
    if ! docker info &> /dev/null; then
        log_error "Docker daemon is not running"
        exit 1
    fi
    log_success "Docker daemon is running"
    
    # Check Python
    if ! command -v python3 &> /dev/null; then
        log_error "Python 3 is not installed"
        exit 1
    fi
    log_success "Python 3 is available"
    
    # Check workspace structure
    if [[ ! -f "src/orchestrator.py" ]]; then
        log_error "Invalid workspace structure - src/orchestrator.py not found"
        exit 1
    fi
    log_success "Workspace structure is valid"
}

# Setup Python environment
setup_python_env() {
    log_info "Setting up Python environment..."
    
    if [[ ! -d "$VENV_DIR" ]]; then
        python3 -m venv "$VENV_DIR"
        log_success "Virtual environment created"
    else
        log_info "Virtual environment already exists"
    fi
    
    source "$VENV_DIR/bin/activate"
    pip install -r requirements.txt
    log_success "Python dependencies installed"
}

# Build Docker images
build_docker_images() {
    log_info "Building Docker images..."
    
    # Create Docker network
    if ! docker network inspect "$DOCKER_NETWORK" &> /dev/null; then
        docker network create "$DOCKER_NETWORK"
        log_success "Docker network created: $DOCKER_NETWORK"
    else
        log_info "Docker network already exists: $DOCKER_NETWORK"
    fi
    
    # Build browser VM image
    log_info "Building browser VM image..."
    docker build -t "$DOCKER_IMAGE" browser-vm-template/
    log_success "Browser VM image built: $DOCKER_IMAGE"
    
    # Show image info
    IMAGE_SIZE=$(docker images --format "table {{.Size}}" "$DOCKER_IMAGE" | tail -n 1)
    log_info "Image size: $IMAGE_SIZE"
}

# Validate system
validate_system() {
    log_info "Validating system..."
    
    # Run validation script
    source "$VENV_DIR/bin/activate"
    
    if python validate_system.py; then
        log_success "System validation passed"
    else
        log_warning "System validation had issues (check logs above)"
    fi
}

# Start services
start_services() {
    log_info "Starting services with Docker Compose..."
    
    # Start MQTT broker and orchestrator
    docker-compose up -d mqtt-broker orchestrator
    
    log_success "Services started"
    log_info "MQTT Broker: localhost:1883 (WebSocket: 9001)"
    log_info "Orchestrator: localhost:8000"
}

# Stop services
stop_services() {
    log_info "Stopping services..."
    
    docker-compose down
    log_success "Services stopped"
}

# Show status
show_status() {
    log_info "System Status:"
    echo
    
    # Docker containers
    echo "🐳 Docker Containers:"
    docker ps --format "table {{.Names}}\t{{.Status}}\t{{.Ports}}" | grep -E "(ai-scraper|NAMES)"
    echo
    
    # Docker images
    echo "📦 Docker Images:"
    docker images --format "table {{.Repository}}\t{{.Tag}}\t{{.Size}}" | grep -E "(ai-scraper|REPOSITORY)"
    echo
    
    # Docker network
    echo "🌐 Docker Network:"
    docker network inspect "$DOCKER_NETWORK" --format "{{.Name}}: {{.Driver}} ({{.IPAM.Config}})" 2>/dev/null || echo "Network not found"
    echo
}

# Cleanup
cleanup() {
    log_info "Cleaning up..."
    
    # Stop containers
    docker-compose down
    
    # Remove containers
    docker container prune -f
    
    # Remove images (optional)
    read -p "Remove Docker images? (y/N): " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        docker rmi "$DOCKER_IMAGE" 2>/dev/null || true
        docker image prune -f
        log_success "Docker images removed"
    fi
    
    # Remove network
    docker network rm "$DOCKER_NETWORK" 2>/dev/null || true
    
    log_success "Cleanup complete"
}

# Main menu
show_menu() {
    echo
    echo "🚀 AI Scraper VM Deployment Options:"
    echo "1. 🔧 Full Setup (Prerequisites + Build + Validate)"
    echo "2. 🐳 Build Docker Images"
    echo "3. ✅ Validate System"
    echo "4. ▶️  Start Services"
    echo "5. ⏹️  Stop Services"
    echo "6. 📊 Show Status"
    echo "7. 🧹 Cleanup"
    echo "8. 🚪 Exit"
    echo
}

# Main script
main() {
    if [[ $# -eq 0 ]]; then
        # Interactive mode
        while true; do
            show_menu
            read -p "Select option (1-8): " choice
            echo
            
            case $choice in
                1)
                    check_prerequisites
                    setup_python_env
                    build_docker_images
                    validate_system
                    ;;
                2)
                    build_docker_images
                    ;;
                3)
                    validate_system
                    ;;
                4)
                    start_services
                    ;;
                5)
                    stop_services
                    ;;
                6)
                    show_status
                    ;;
                7)
                    cleanup
                    ;;
                8)
                    log_info "Goodbye!"
                    exit 0
                    ;;
                *)
                    log_error "Invalid option"
                    ;;
            esac
            
            echo
            read -p "Press Enter to continue..."
        done
    else
        # Command line mode
        case $1 in
            "setup")
                check_prerequisites
                setup_python_env
                build_docker_images
                validate_system
                ;;
            "build")
                build_docker_images
                ;;
            "validate")
                validate_system
                ;;
            "start")
                start_services
                ;;
            "stop")
                stop_services
                ;;
            "status")
                show_status
                ;;
            "cleanup")
                cleanup
                ;;
            *)
                echo "Usage: $0 [setup|build|validate|start|stop|status|cleanup]"
                exit 1
                ;;
        esac
    fi
}

# Run main function
main "$@"