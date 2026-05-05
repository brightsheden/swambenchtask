#!/bin/bash
set -e

echo "Running SwarmBench Flask Multi-Bug Fix Verifier..."

python3 /tests/verify.py 2>&1 | tee /logs/verifier/test-output.log
exit_code=$?
set -e

# Ensure reward.txt exists
if [ ! -f /logs/verifier/reward.txt ]; then
  if [ "${exit_code}" -eq 0 ]; then
    echo 1 > /logs/verifier/reward.txt
  else
    echo 0 > /logs/verifier/reward.txt
  fi
fi

echo "Verification complete. Exit code: ${exit_code}"
cat /logs/verifier/reward.txt

exit "${exit_code}"
