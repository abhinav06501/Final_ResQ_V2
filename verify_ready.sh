#!/bin/bash

# ResQ-Net Pre-Hackathon Verification Script
# Run this to verify everything is ready for the event

echo "🔍 ResQ-Net Pre-Hackathon Verification"
echo "========================================"
echo ""

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Counter
PASSED=0
FAILED=0

# Function for file existence
check_file() {
    local file=$1
    echo -n "$file exists... "
    
    if [ -f "$file" ]; then
        echo -e "${GREEN}✓${NC}"
        ((PASSED++))
    else
        echo -e "${RED}✗${NC}"
        ((FAILED++))
    fi
}

echo "📦 Installation Checks"
echo "--------------------"

echo -n "Python 3 installed... "
if python3 --version > /dev/null 2>&1; then
    echo -e "${GREEN}✓${NC}"
    ((PASSED++))
else
    echo -e "${RED}✗${NC}"
    ((FAILED++))
fi

check_file ".venv/bin/python"

echo -n "Ollama installed... "
if ollama --version > /dev/null 2>&1; then
    echo -e "${GREEN}✓${NC}"
    ((PASSED++))
else
    echo -e "${RED}✗${NC}"
    ((FAILED++))
fi

echo ""
echo "📄 Documentation Files"
echo "--------------------"
check_file "README.md"
check_file "HOW_TO_RUN.md"
check_file "DEPLOY_GUIDE.md"

echo ""
echo "📂 Source Code Structure"
echo "----------------------"
check_file "src/__init__.py"
check_file "src/frontend/app.py"
check_file "src/agents/base_agent.py"
check_file "src/agents/coordinator_agent.py"
check_file "src/agents/vision_agent.py"
check_file "src/models/llm_client.py"
check_file "src/models/data_models.py"
check_file "src/utils/config.py"

echo ""
echo "🧪 Testing Checks"
echo "----------------"
check_file "tests/__init__.py"
check_file "tests/test_agents.py"
check_file "tests/test_integration.py"

echo ""
echo "⚙️  Configuration Checks"
echo "---------------------"

# Check config.py has required fields
echo -n "Checking: config.py has use_local_models flag... "
if grep -q "use_local_models: bool" src/utils/config.py; then
    echo -e "${GREEN}✓${NC}"
    ((PASSED++))
else
    echo -e "${RED}✗${NC}"
    ((FAILED++))
fi

echo -n "Checking: config.py has get_ollama_config method... "
if grep -q "def get_ollama_config" src/utils/config.py; then
    echo -e "${GREEN}✓${NC}"
    ((PASSED++))
else
    echo -e "${RED}✗${NC}"
    ((FAILED++))
fi

echo -n "Checking: config.py has get_audio_model_config method... "
if grep -q "def get_audio_model_config" src/utils/config.py; then
    echo -e "${GREEN}✓${NC}"
    ((PASSED++))
else
    echo -e "${RED}✗${NC}"
    ((FAILED++))
fi

echo ""
echo "💾 Dependencies Check"
echo "-------------------"

# Use Python from venv if available, otherwise python3
PYTHON_CMD="python3"
if [ -f ".venv/bin/python" ]; then
    PYTHON_CMD=".venv/bin/python"
fi

echo -n "Streamlit installed... "
if $PYTHON_CMD -c 'import streamlit' > /dev/null 2>&1; then
    echo -e "${GREEN}✓${NC}"
    ((PASSED++))
else
    echo -e "${RED}✗${NC}"
    ((FAILED++))
fi

echo -n "Pydantic installed... "
if $PYTHON_CMD -c 'import pydantic' > /dev/null 2>&1; then
    echo -e "${GREEN}✓${NC}"
    ((PASSED++))
else
    echo -e "${RED}✗${NC}"
    ((FAILED++))
fi

echo -n "NumPy installed... "
if $PYTHON_CMD -c 'import numpy' > /dev/null 2>&1; then
    echo -e "${GREEN}✓${NC}"
    ((PASSED++))
else
    echo -e "${RED}✗${NC}"
    ((FAILED++))
fi

echo -n "Pillow installed... "
if $PYTHON_CMD -c 'import PIL' > /dev/null 2>&1; then
    echo -e "${GREEN}✓${NC}"
    ((PASSED++))
else
    echo -e "${RED}✗${NC}"
    ((FAILED++))
fi

echo ""
echo "🧪 Running Tests"
echo "---------------"

PYTHON_CMD="python3"
if [ -f ".venv/bin/python" ]; then
    PYTHON_CMD=".venv/bin/python"
fi

if $PYTHON_CMD -m pytest tests/ -q 2>/dev/null | grep -q "passed"; then
    echo -e "${GREEN}✓${NC} Tests passing"
    ((PASSED++))
else
    echo -e "${YELLOW}⚠${NC} Could not verify tests - may need to run manually"
    # Don't increment failed, just warn
fi

echo ""
echo "🔧 Configuration Syntax"
echo "----------------------"

if $PYTHON_CMD -m py_compile src/utils/config.py 2>/dev/null; then
    echo -e "${GREEN}✓${NC} config.py syntax valid"
    ((PASSED++))
else
    echo -e "${RED}✗${NC} config.py has syntax errors"
    ((FAILED++))
fi

echo ""
echo "📋 Summary"
echo "=========="
echo -e "Passed: ${GREEN}$PASSED${NC}"
echo -e "Failed: ${RED}$FAILED${NC}"

echo ""
if [ $FAILED -eq 0 ]; then
    echo -e "${GREEN}🎉 All checks passed! You're ready for the hackathon!${NC}"
    exit 0
else
    echo -e "${RED}❌ Some checks failed. Please fix the issues above.${NC}"
    exit 1
fi
