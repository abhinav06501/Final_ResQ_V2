#!/bin/bash
# ResQ-Net Quick Setup Script
# Run this script to set up ResQ-Net on your system

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${BLUE}========================================${NC}"
echo -e "${BLUE}   ResQ-Net Setup Script${NC}"
echo -e "${BLUE}========================================${NC}"

# Detect platform
if [[ "$OSTYPE" == "darwin"* ]]; then
    PLATFORM="macOS"
elif [[ "$OSTYPE" == "linux-gnu"* ]]; then
    PLATFORM="Linux"
elif [[ "$OSTYPE" == "msys" ]]; then
    PLATFORM="Windows"
else
    PLATFORM="Unknown"
fi

echo -e "\n${BLUE}Detected Platform: ${GREEN}$PLATFORM${NC}"

# Check Python version
echo -e "\n${BLUE}Checking Python installation...${NC}"
if ! command -v python3 &> /dev/null; then
    echo -e "${RED}✗ Python 3 not found${NC}"
    echo "Please install Python 3.10 or higher from https://www.python.org"
    exit 1
fi

PYTHON_VERSION=$(python3 --version | cut -d' ' -f2)
echo -e "${GREEN}✓ Python ${PYTHON_VERSION} found${NC}"

# Check if Python version >= 3.10
MIN_VERSION="3.10"
if [[ $(echo "$PYTHON_VERSION < $MIN_VERSION" | bc) -eq 1 ]]; then
    echo -e "${RED}✗ Python $MIN_VERSION or higher required, found $PYTHON_VERSION${NC}"
    exit 1
fi

# Create virtual environment
echo -e "\n${BLUE}Setting up Python virtual environment...${NC}"
if [ ! -d "venv" ]; then
    python3 -m venv venv
    echo -e "${GREEN}✓ Virtual environment created${NC}"
else
    echo -e "${YELLOW}⚠ Virtual environment already exists${NC}"
fi

# Activate virtual environment
source venv/bin/activate || . venv/Scripts/activate 2>/dev/null
echo -e "${GREEN}✓ Virtual environment activated${NC}"

# Upgrade pip
echo -e "\n${BLUE}Upgrading pip...${NC}"
pip install --upgrade pip > /dev/null 2>&1
echo -e "${GREEN}✓ pip upgraded${NC}"

# Install dependencies
echo -e "\n${BLUE}Installing dependencies...${NC}"
pip install -r requirements.txt > /dev/null 2>&1
echo -e "${GREEN}✓ Dependencies installed${NC}"

# Check Ollama installation
echo -e "\n${BLUE}Checking Ollama installation...${NC}"
if command -v ollama &> /dev/null; then
    echo -e "${GREEN}✓ Ollama found${NC}"
else
    echo -e "${YELLOW}⚠ Ollama not found in PATH${NC}"
    echo "Please install Ollama:"
    if [[ "$PLATFORM" == "macOS" ]]; then
        echo "  brew install ollama"
        echo "  or download from https://ollama.ai"
    elif [[ "$PLATFORM" == "Linux" ]]; then
        echo "  curl -fsSL https://ollama.ai/install.sh | sh"
    fi
fi

# Check Ollama service
echo -e "\n${BLUE}Checking Ollama service...${NC}"
if curl -s http://localhost:11434/api/tags > /dev/null 2>&1; then
    echo -e "${GREEN}✓ Ollama service is running${NC}"
else
    echo -e "${YELLOW}⚠ Ollama service not responding${NC}"
    echo "Start Ollama with: ollama serve"
fi

# Run environment setup
echo -e "\n${BLUE}Running environment verification...${NC}"
python setup_environment.py

echo -e "\n${GREEN}========================================${NC}"
echo -e "${GREEN}  Setup Complete! 🎉${NC}"
echo -e "${GREEN}========================================${NC}"

echo -e "\n${BLUE}Next Steps:${NC}"
echo ""
echo -e "${YELLOW}1. Start Ollama (in a new terminal):${NC}"
echo "   ollama serve"
echo ""
echo -e "${YELLOW}2. Start ResQ-Net (in another terminal):${NC}"
echo "   source venv/bin/activate"
echo "   streamlit run src/frontend/app.py"
echo ""
echo -e "${YELLOW}3. Open in your browser:${NC}"
echo "   http://localhost:8501"
echo ""
echo -e "${YELLOW}For more information:${NC}"
echo "   - README.md       - Project overview"
echo "   - DEPLOYMENT.md   - Deployment guide"
echo "   - CONTRIBUTING.md - Development guide"
echo ""

exit 0
