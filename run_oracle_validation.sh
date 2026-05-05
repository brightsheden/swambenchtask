#!/bin/bash
# Oracle Validation Script for SwarmBench Flask Multi-Bug Fix Task
# Run this in a NEW terminal after adding your user to the docker group

set -e

echo "=================================================="
echo "SwarmBench Oracle Validation"
echo "=================================================="
echo ""

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check Docker access
echo "Step 1: Checking Docker access..."
if docker ps > /dev/null 2>&1; then
    echo -e "${GREEN}✓ Docker is accessible${NC}"
else
    echo -e "${RED}✗ Docker is not accessible${NC}"
    echo ""
    echo "Please run these commands first:"
    echo "  sudo usermod -aG docker \$USER"
    echo "  newgrp docker"
    echo ""
    echo "Or open a NEW terminal window after adding yourself to docker group"
    exit 1
fi

# Navigate to harbor directory
echo ""
echo "Step 2: Navigating to Harbor directory..."
cd /home/shedenbright/Desktop/Projects/swambentask/harbor
echo -e "${GREEN}✓ In Harbor directory${NC}"

# Check if uv is available
echo ""
echo "Step 3: Checking uv (Python package manager)..."
if command -v uv > /dev/null 2>&1; then
    echo -e "${GREEN}✓ uv is available${NC}"
else
    echo -e "${YELLOW}! uv not found, installing...${NC}"
    curl -LsSf https://astral.sh/uv/install.sh | sh
    export PATH="$HOME/.cargo/bin:$PATH"
fi

# Run oracle validation
echo ""
echo "Step 4: Running oracle validation..."
echo -e "${YELLOW}This may take 5-10 minutes (building Docker image + running solution)${NC}"
echo ""

TASK_DIR="/home/shedenbright/Desktop/Projects/swambentask/multi-bug-fix-task"
LOGS_DIR="${TASK_DIR}/execution_logs"

# Create logs directory
mkdir -p "$LOGS_DIR"

# Run harbor
uv run harbor run \
  -p "$TASK_DIR" \
  -a oracle \
  -k 1 \
  -n 1 \
  --job-name "oracle" \
  --jobs-dir "$LOGS_DIR" \
  --quiet

echo ""
echo "=================================================="
echo "Oracle Validation Complete!"
echo "=================================================="
echo ""

# Find and display the reward
REWARD_FILE=$(find "$LOGS_DIR/oracle" -name "reward.txt" 2>/dev/null | head -1)

if [ -f "$REWARD_FILE" ]; then
    REWARD=$(cat "$REWARD_FILE")
    echo "Oracle Reward: $REWARD"
    echo ""

    if [ "$REWARD" = "1.0" ] || [ "$REWARD" = "1" ]; then
        echo -e "${GREEN}🎉 SUCCESS! Oracle scored 1.0${NC}"
        echo ""
        echo "Next steps:"
        echo "  1. Update gap_strategy.md with oracle results"
        echo "  2. Create submission ZIP"
        echo "  3. Submit!"
    else
        echo -e "${YELLOW}⚠ Oracle score is $REWARD (expected 1.0)${NC}"
        echo ""
        echo "Debug steps:"
        echo "  1. Check logs: $LOGS_DIR/oracle/*/logs/"
        echo "  2. Review verifier output: $LOGS_DIR/oracle/*/logs/verifier/test-output.log"
        echo "  3. Check solution output: $LOGS_DIR/oracle/*/logs/agent/"
    fi
else
    echo -e "${RED}✗ Could not find reward.txt${NC}"
    echo "Check logs at: $LOGS_DIR"
fi

echo ""
echo "Full logs available at: $LOGS_DIR"
