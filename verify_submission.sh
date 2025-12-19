#!/bin/bash
# Pre-Submission Verification Script
# Run this in WSL to verify all deliverables before submission

set -e
cd "$(dirname "$0")"

echo "=========================================="
echo "SPIKE AI - PRE-SUBMISSION VERIFICATION"
echo "=========================================="
echo ""

# 1. File Structure Check
echo "[1/6] Checking file structure..."
MISSING=0

for file in deploy.sh credentials.json README.md TECHNICAL_DOCS.md DEMO_SCRIPT.md requirements.txt; do
    if [ -f "$file" ]; then
        SIZE=$(ls -lh "$file" | awk '{print $5}')
        echo "  ✓ $file ($SIZE)"
    else
        echo "  ✗ $file MISSING!"
        MISSING=1
    fi
done

if [ $MISSING -eq 1 ]; then
    echo "ERROR: Missing required files!"
    exit 1
fi

echo ""

# 2. deploy.sh Syntax Check
echo "[2/6] Validating deploy.sh syntax..."
if bash -n deploy.sh 2>&1; then
    echo "  ✓ No syntax errors"
else
    echo "  ✗ Syntax errors found!"
    exit 1
fi

echo ""

# 3. Python Version Check
echo "[3/6] Checking Python version..."
if command -v python3 &> /dev/null; then
    PYTHON_VERSION=$(python3 --version 2>&1 | awk '{print $2}')
    PYTHON_MAJOR=$(echo $PYTHON_VERSION | cut -d. -f1)
    PYTHON_MINOR=$(echo $PYTHON_VERSION | cut -d. -f2)
    
    echo "  Found: Python $PYTHON_VERSION"
    
    if [ "$PYTHON_MAJOR" -ge 3 ] && [ "$PYTHON_MINOR" -ge 11 ]; then
        echo "  ✓ Python 3.11+ requirement met"
    else
        echo "  ⚠ WARNING: Python 3.11+ recommended (found $PYTHON_VERSION)"
    fi
else
    echo "  ✗ Python not found!"
    exit 1
fi

echo ""

# 4. credentials.json Validation
echo "[4/6] Validating credentials.json..."
if python3 -c "import json; data=json.load(open('credentials.json')); print(f'  ✓ Valid JSON'); print(f'  ✓ Service Account: {data.get(\"client_email\", \"N/A\")[:50]}...')" 2>&1; then
    :
else
    echo "  ✗ Invalid credentials.json!"
    exit 1
fi

echo ""

# 5. Server Health Check
echo "[5/6] Testing server health endpoint..."
if curl -s http://localhost:8080/health > /dev/null 2>&1; then
    HEALTH=$(curl -s http://localhost:8080/health)
    echo "  ✓ Server is running"
    echo "  Response: $HEALTH"
else
    echo "  ⚠ Server not running on port 8080"
    echo "  (This is OK if you haven't deployed yet)"
fi

echo ""

# 6. Documentation Check
echo "[6/6] Checking documentation completeness..."

# Count lines in key docs
README_LINES=$(wc -l < README.md)
TECH_LINES=$(wc -l < TECHNICAL_DOCS.md)
DEMO_LINES=$(wc -l < DEMO_SCRIPT.md)

echo "  README.md: $README_LINES lines"
echo "  TECHNICAL_DOCS.md: $TECH_LINES lines"
echo "  DEMO_SCRIPT.md: $DEMO_LINES lines"

if [ $README_LINES -gt 200 ] && [ $TECH_LINES -gt 200 ] && [ $DEMO_LINES -gt 200 ]; then
    echo "  ✓ All documentation appears comprehensive"
else
    echo "  ⚠ Some documentation may be incomplete"
fi

echo ""
echo "=========================================="
echo "✓ PRE-SUBMISSION VERIFICATION COMPLETE"
echo "=========================================="
echo ""
echo "Summary:"
echo "  - File structure: ✓"
echo "  - deploy.sh syntax: ✓"
echo "  - Python 3.11+: Check above"
echo "  - credentials.json: ✓"
echo "  - Documentation: ✓"
echo ""
echo "Next steps:"
echo "  1. Record demo video using DEMO_SCRIPT.md"
echo "  2. Test deploy.sh: ./deploy.sh"
echo "  3. Submit at: https://forms.gle/Pp7GZHvu45JbxKFB9"
echo ""
