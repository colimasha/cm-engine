#!/bin/bash

# CM-Engine Installation Script
# Usage: ./install.sh

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

echo -e "${GREEN}"
echo "=================================================="
echo "  CM-Engine Installation Script"
echo "=================================================="
echo -e "${NC}"

# Check Python version
echo -e "${YELLOW}[1/5] Checking Python version...${NC}"
if ! command -v python3 &> /dev/null; then
    echo -e "${RED}Error: Python 3 is not installed${NC}"
    exit 1
fi

PYTHON_VERSION=$(python3 --version | cut -d' ' -f2 | cut -d'.' -f1,2)
REQUIRED_VERSION="3.8"

if [ "$(printf '%s\n' "$REQUIRED_VERSION" "$PYTHON_VERSION" | sort -V | head -n1)" != "$REQUIRED_VERSION" ]; then
    echo -e "${RED}Error: Python 3.8+ is required (found $PYTHON_VERSION)${NC}"
    exit 1
fi

echo -e "${GREEN}✓ Python $PYTHON_VERSION detected${NC}"

# Create virtual environment
echo -e "${YELLOW}[2/5] Creating virtual environment...${NC}"
if [ -d "venv" ]; then
    echo -e "${YELLOW}  Virtual environment already exists, skipping...${NC}"
else
    python3 -m venv venv
    echo -e "${GREEN}✓ Virtual environment created${NC}"
fi

# Activate virtual environment
echo -e "${YELLOW}[3/5] Activating virtual environment...${NC}"
source venv/bin/activate

# Install dependencies
echo -e "${YELLOW}[4/5] Installing dependencies...${NC}"
pip install --upgrade pip
pip install -r requirements.txt

echo -e "${GREEN}✓ Dependencies installed${NC}"

# Create necessary directories
echo -e "${YELLOW}[5/5] Setting up directories...${NC}"
mkdir -p reports logs config modules tests

# Create default config if not exists
if [ ! -f "config/config.yaml" ]; then
    cat > config/config.yaml <<EOF
# CM-Engine Configuration
rate_limit: 10
timeout: 10
user_agent: "CM-Engine/1.0"

modules:
  ssrf:
    callback_domain: "burpcollaborator.net"
    metadata_timeout: 5
  
  jwt:
    common_secrets:
      - secret
      - password
      - admin
      - test
      - 123456

reporting:
  format: text
  color: true
  verbose: false
EOF
    echo -e "${GREEN}✓ Created default config${NC}"
fi

echo -e "${GREEN}"
echo "=================================================="
echo "  Installation Complete!"
echo "=================================================="
echo -e "${NC}"

echo "To get started:"
echo -e "  1. Activate the environment: ${GREEN}source venv/bin/activate${NC}"
echo -e "  2. Run a scan: ${GREEN}python cm_engine.py -u https://example.com${NC}"
echo -e "  3. View help: ${GREEN}python cm_engine.py --help${NC}"
echo ""
echo "Docker alternative:"
echo -e "  ${GREEN}docker build -t cm-engine .${NC}"
echo -e "  ${GREEN}docker run cm-engine -u https://example.com${NC}"
echo ""
echo -e "${YELLOW}Remember: Only test targets you have permission to scan!${NC}"