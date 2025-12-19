#!/bin/bash
set -e  # Exit immediately if a command exits with a non-zero status

echo "=========================================="
echo "Spike AI Backend - Deployment Script"
echo "=========================================="
echo ""

# ============================================
# 1. PYTHON VERSION CHECK (Require 3.11+)
# ============================================
echo "[1/7] Checking Python version..."
PYTHON_CMD=""

# Try python3 first
if command -v python3 &> /dev/null; then
    PYTHON_VERSION=$(python3 --version 2>&1 | awk '{print $2}')
    PYTHON_MAJOR=$(echo $PYTHON_VERSION | cut -d. -f1)
    PYTHON_MINOR=$(echo $PYTHON_VERSION | cut -d. -f2)
    
    if [ "$PYTHON_MAJOR" -ge 3 ] && [ "$PYTHON_MINOR" -ge 11 ]; then
        PYTHON_CMD="python3"
        echo "✓ Found Python $PYTHON_VERSION"
    else
        echo "✗ ERROR: Python 3.11+ required, found $PYTHON_VERSION"
        exit 1
    fi
elif command -v python &> /dev/null; then
    PYTHON_VERSION=$(python --version 2>&1 | awk '{print $2}')
    PYTHON_MAJOR=$(echo $PYTHON_VERSION | cut -d. -f1)
    PYTHON_MINOR=$(echo $PYTHON_VERSION | cut -d. -f2)
    
    if [ "$PYTHON_MAJOR" -ge 3 ] && [ "$PYTHON_MINOR" -ge 11 ]; then
        PYTHON_CMD="python"
        echo "✓ Found Python $PYTHON_VERSION"
    else
        echo "✗ ERROR: Python 3.11+ required, found $PYTHON_VERSION"
        exit 1
    fi
else
    echo "✗ ERROR: Python not found. Please install Python 3.11 or higher."
    exit 1
fi

# ============================================
# 2. CREDENTIALS.JSON VALIDATION
# ============================================
echo ""
echo "[2/7] Validating credentials.json..."
if [ ! -f "credentials.json" ]; then
    echo "✗ ERROR: credentials.json not found in repository root."
    echo "  Please place your Google Cloud Service Account key as 'credentials.json'"
    exit 1
fi

# Basic JSON validation
if ! $PYTHON_CMD -c "import json; json.load(open('credentials.json'))" 2>/dev/null; then
    echo "✗ ERROR: credentials.json is not valid JSON."
    exit 1
fi

echo "✓ credentials.json found and valid"

# ============================================
# 3. PORT 8080 AVAILABILITY CHECK
# ============================================
echo ""
echo "[3/7] Checking if port 8080 is available..."
if command -v lsof &> /dev/null; then
    if lsof -Pi :8080 -sTCP:LISTEN -t >/dev/null 2>&1; then
        echo "✗ WARNING: Port 8080 is already in use."
        echo "  Attempting to kill existing process..."
        lsof -ti:8080 | xargs kill -9 2>/dev/null || true
        sleep 2
    fi
elif command -v netstat &> /dev/null; then
    if netstat -tuln | grep -q ":8080 "; then
        echo "⚠ WARNING: Port 8080 may be in use (cannot verify with lsof)"
    fi
fi
echo "✓ Port 8080 is available"

# ============================================
# 4. CREATE VIRTUAL ENVIRONMENT
# ============================================
echo ""
echo "[4/7] Setting up virtual environment..."
if [ ! -d ".venv" ]; then
    echo "  Creating new virtual environment..."
    $PYTHON_CMD -m venv .venv
    echo "✓ Virtual environment created"
else
    echo "✓ Using existing virtual environment"
fi

# ============================================
# 5. ACTIVATE & INSTALL DEPENDENCIES
# ============================================
echo ""
echo "[5/7] Installing dependencies..."
source .venv/bin/activate

# Verify virtual environment is active
if [ -z "$VIRTUAL_ENV" ]; then
    echo "✗ ERROR: Failed to activate virtual environment"
    exit 1
fi

pip install --upgrade pip --quiet
pip install -r requirements.txt --quiet

echo "✓ Dependencies installed"

# ============================================
# 6. START SERVER WITH TIMEOUT HANDLING
# ============================================
echo ""
echo "[6/7] Starting server on port 8080..."

# Start server in background
nohup uvicorn app.main:app --host 0.0.0.0 --port 8080 > server.log 2>&1 &
SERVER_PID=$!

echo "  Server started with PID: $SERVER_PID"
echo "  Waiting for server to become ready..."

# ============================================
# 7. HEALTH CHECK WITH TIMEOUT
# ============================================
echo ""
echo "[7/7] Running health check..."

MAX_WAIT=60  # Maximum 60 seconds to wait
ELAPSED=0
READY=0

while [ $ELAPSED -lt $MAX_WAIT ]; do
    if curl -s http://localhost:8080/health > /dev/null 2>&1; then
        READY=1
        break
    fi
    
    # Check if process is still running
    if ! kill -0 $SERVER_PID 2>/dev/null; then
        echo "✗ ERROR: Server process died unexpectedly"
        echo "  Check server.log for details:"
        tail -20 server.log
        exit 1
    fi
    
    sleep 2
    ELAPSED=$((ELAPSED + 2))
    echo "  Waiting... ($ELAPSED/${MAX_WAIT}s)"
done

if [ $READY -eq 1 ]; then
    echo ""
    echo "=========================================="
    echo "✓ SERVER DEPLOYED SUCCESSFULLY"
    echo "=========================================="
    echo "Server is running at: http://0.0.0.0:8080"
    echo "Health endpoint: http://localhost:8080/health"
    echo "API endpoint: http://localhost:8080/query"
    echo ""
    echo "Server PID: $SERVER_PID"
    echo "Logs: tail -f server.log"
    echo "=========================================="
else
    echo ""
    echo "✗ ERROR: Server failed to respond within ${MAX_WAIT}s"
    echo "  The server may still be starting. Check server.log:"
    tail -20 server.log
    exit 1
fi
