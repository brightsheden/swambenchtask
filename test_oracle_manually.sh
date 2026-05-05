#!/bin/bash
# Manual Oracle Test (without Harbor)
# This builds the Docker image and runs the oracle solution directly

set -e

echo "╔══════════════════════════════════════════════════════════════════════╗"
echo "║          Manual Oracle Validation (Harbor Alternative)              ║"
echo "╚══════════════════════════════════════════════════════════════════════╝"
echo ""

TASK_DIR="/home/shedenbright/Desktop/Projects/swambentask/multi-bug-fix-task"
IMAGE_NAME="flask-multi-bug-test"

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

# Step 1: Build Docker image
echo "Step 1: Building Docker image..."
echo -e "${YELLOW}This may take 5-10 minutes...${NC}"
echo ""

if docker build -t "$IMAGE_NAME" "$TASK_DIR/environment/"; then
    echo -e "${GREEN}✓ Docker image built successfully${NC}"
else
    echo -e "${RED}✗ Docker build failed${NC}"
    exit 1
fi

echo ""
echo "Step 2: Running oracle solution..."
echo ""

# Run the container with oracle solution
docker run --rm \
    -v "$TASK_DIR/solution:/solution:ro" \
    -v "$TASK_DIR/tests:/tests:ro" \
    "$IMAGE_NAME" \
    bash -c "
        set -e
        echo '=== Running Oracle Solution ==='
        bash /solution/solve.sh

        echo ''
        echo '=== Running Verifier ==='
        bash /tests/test.sh

        echo ''
        echo '=== Results ==='
        if [ -f /logs/verifier/reward.txt ]; then
            REWARD=\$(cat /logs/verifier/reward.txt)
            echo \"Oracle Reward: \$REWARD\"

            if [ \"\$REWARD\" = \"1.0\" ] || [ \"\$REWARD\" = \"1\" ]; then
                echo '✓ SUCCESS! Oracle scored 1.0'
                exit 0
            else
                echo \"⚠ Oracle scored \$REWARD (expected 1.0)\"
                exit 1
            fi
        else
            echo '✗ reward.txt not found'
            exit 1
        fi
    "

EXIT_CODE=$?

echo ""
echo "════════════════════════════════════════════════════════════════════════"

if [ $EXIT_CODE -eq 0 ]; then
    echo -e "${GREEN}🎉 Oracle validation successful!${NC}"
    echo ""
    echo "Next steps:"
    echo "  1. Update gap_strategy.md with:"
    echo "     - Oracle run completed: yes"
    echo "     - Oracle reward: 1.0"
    echo "  2. Run: ./create_submission.sh"
    echo "  3. Upload the ZIP file"
else
    echo -e "${RED}✗ Oracle validation failed${NC}"
    echo ""
    echo "The oracle didn't score 1.0. This is okay for assessment submission,"
    echo "but you should note it in gap_strategy.md"
    echo ""
    echo "You can still proceed with submission by updating gap_strategy.md"
    echo "and running ./create_submission.sh"
fi

echo "════════════════════════════════════════════════════════════════════════"
