#!/bin/bash
# Simplified deploy.sh test for WSL (uses Windows Python via /mnt/c/)

set -e
cd "$(dirname "$0")"

echo "=========================================="
echo "Spike AI - WSL Deploy Test"
echo "=========================================="
echo ""

echo "[1/5] Using Windows Python..."
PYTHON_CMD="/mnt/c/Users/ashwi/AppData/Local/Programs/Python/Python312/python.exe"

if [ ! -f "$PYTHON_CMD" ]; then
    echo "Looking for Python..."
    PYTHON_CMD=$(which python3.exe || which python.exe || echo "")
fi

if [ -z "$PYTHON_CMD" ]; then
    echo "✗ Python not found"
    exit 1
fi

PYTHON_VERSION=$($PYTHON_CMD --version 2>&1)
echo "✓ Found: $PYTHON_VERSION"

echo ""
echo "[2/5] Checking credentials.json..."
if [ ! -f "credentials.json" ]; then
    echo "✗ credentials.json not found"
    exit 1
fi

if ! $PYTHON_CMD -c "import json; json.load(open('credentials.json'))" 2>/dev/null; then
    echo "✗ Invalid JSON"
    exit 1
fi
echo "✓ Valid"

echo ""
echo "[3/5] Checking port 8080..."
if netstat.exe -an | grep -q ":8080.*LISTENING"; then
    echo "⚠ Port in use (expected, we just killed it)"
else
    echo "✓ Port available"
fi

echo ""
echo "[4/5] Installing dependencies (Windows Python)..."
$PYTHON_CMD -m pip install -q -r requirements.txt

echo "✓ Dependencies installed"

echo ""
echo "[5/5] Testing server startup..."
echo "Starting server in background..."

# Start server using Windows Python
$PYTHON_CMD -m uvicorn app.main:app --host 0.0.0.0 --port 8080 > server.log 2>&1 &
SERVER_PID=$!

echo "Server PID: $SERVER_PID"
echo "Waiting 10 seconds..."
sleep 10

echo ""
echo "Testing health endpoint..."
if curl -s http://localhost:8080/health > /dev/null 2>&1; then
    HEALTH=$(curl -s http://localhost:8080/health)
    echo "✓ Server is healthy!"
    echo "  Response: $HEALTH"
    echo ""
    echo "=========================================="
    echo "✓ DEPLOY TEST SUCCESSFUL"
    echo "=========================================="
else
    echo "✗ Health check failed"
    echo "Check server.log for errors"
    tail -20 server.log
    exit 1
fi
