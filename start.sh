#!/bin/bash

# Iris-Sync Complete Startup Script
# Starts both backend and frontend automatically

echo ""
echo "🌌 =================================="
echo "   IRIS-SYNC STARTUP"
echo "   Complete System Launcher"
echo "================================== 🌌"
echo ""

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to print colored output
print_success() {
    echo -e "${GREEN}✓${NC} $1"
}

print_error() {
    echo -e "${RED}✗${NC} $1"
}

print_info() {
    echo -e "${BLUE}ℹ${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}⚠${NC} $1"
}

# Check if backend directory exists
if [ ! -d "backend" ]; then
    print_error "Backend directory not found!"
    print_info "Please run this script from the project root directory"
    exit 1
fi

# Check if virtual environment exists
if [ ! -d "backend/venv" ]; then
    print_warning "Virtual environment not found"
    print_info "Running installation script..."
    cd backend
    chmod +x install.sh
    ./install.sh
    if [ $? -ne 0 ]; then
        print_error "Installation failed"
        exit 1
    fi
    cd ..
fi

echo ""
print_info "Starting Iris-Sync backend server..."
echo ""

# Start backend in background
cd backend
source venv/bin/activate

# Check if port 5000 is already in use
if lsof -Pi :5000 -sTCP:LISTEN -t >/dev/null 2>&1 ; then
    print_warning "Port 5000 is already in use"
    read -p "Kill existing process? (y/n) " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        lsof -ti:5000 | xargs kill -9 2>/dev/null
        print_success "Killed existing process"
    else
        print_error "Cannot start backend on port 5000"
        exit 1
    fi
fi

# Start backend
python3 app.py > ../backend.log 2>&1 &
BACKEND_PID=$!
cd ..

# Wait for backend to start
print_info "Waiting for backend to start..."
sleep 3

# Check if backend is running
if ps -p $BACKEND_PID > /dev/null; then
    # Test health endpoint
    if curl -s http://localhost:5000/api/health > /dev/null 2>&1; then
        print_success "Backend server running on http://localhost:5000"
        print_success "PID: $BACKEND_PID"
    else
        print_error "Backend started but health check failed"
        print_info "Check backend.log for errors"
    fi
else
    print_error "Backend failed to start"
    print_info "Check backend.log for errors"
    exit 1
fi

echo ""
print_info "Starting frontend server..."
echo ""

# Find available port for frontend (starting from 8080)
FRONTEND_PORT=8080
while lsof -Pi :$FRONTEND_PORT -sTCP:LISTEN -t >/dev/null 2>&1 ; do
    FRONTEND_PORT=$((FRONTEND_PORT + 1))
done

# Start frontend server
python3 -m http.server $FRONTEND_PORT > frontend.log 2>&1 &
FRONTEND_PID=$!

sleep 2

if ps -p $FRONTEND_PID > /dev/null; then
    print_success "Frontend server running on http://localhost:$FRONTEND_PORT"
    print_success "PID: $FRONTEND_PID"
else
    print_error "Frontend failed to start"
    kill $BACKEND_PID 2>/dev/null
    exit 1
fi

# Save PIDs to file for cleanup
echo $BACKEND_PID > .iris_sync_backend.pid
echo $FRONTEND_PID > .iris_sync_frontend.pid

echo ""
echo "=================================="
echo -e "${GREEN}${BOLD}✨ IRIS-SYNC IS RUNNING ✨${NC}"
echo "=================================="
echo ""
print_info "Backend:  http://localhost:5000"
print_info "Frontend: http://localhost:$FRONTEND_PORT/iris-sync-connected.html"
echo ""
print_info "Opening browser..."
echo ""

# Try to open browser
if command -v xdg-open > /dev/null; then
    xdg-open "http://localhost:$FRONTEND_PORT/iris-sync-connected.html" 2>/dev/null
elif command -v open > /dev/null; then
    open "http://localhost:$FRONTEND_PORT/iris-sync-connected.html" 2>/dev/null
elif command -v start > /dev/null; then
    start "http://localhost:$FRONTEND_PORT/iris-sync-connected.html" 2>/dev/null
else
    print_warning "Could not open browser automatically"
    print_info "Please open: http://localhost:$FRONTEND_PORT/iris-sync-connected.html"
fi

echo ""
print_info "Logs are being written to:"
echo "  - backend.log"
echo "  - frontend.log"
echo ""
print_info "To stop the servers, run: ./stop.sh"
print_info "Or press Ctrl+C to stop monitoring"
echo ""

# Monitor logs (optional)
read -p "Monitor backend logs? (y/n) " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    echo ""
    print_info "Monitoring backend logs (Ctrl+C to exit)..."
    echo ""
    tail -f backend.log
fi

# Keep script running
wait
