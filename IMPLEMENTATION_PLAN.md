# SwarmBench Assessment Implementation Plan

**Timeline**: 4 hours  
**Target**: Complete assessment with oracle scoring 1.0  
**Date**: 2026-05-05

---

## Time Allocation (240 minutes total)

### Phase 1: Setup & Design (45 minutes)
- **Task 1**: Setup environment (10 min)
- **Task 2**: Domain selection & task design (35 min)

### Phase 2: Core Files Creation (90 minutes)
- **Task 3**: instruction.md (20 min)
- **Task 4**: task.toml (10 min)
- **Task 5**: decomposition.yaml (20 min)
- **Task 6**: environment/Dockerfile (15 min)
- **Task 7**: solution/solve.sh (25 min)

### Phase 3: Verification System (60 minutes)
- **Task 8**: tests/test.sh (10 min)
- **Task 9**: tests/verify.py or judge.py (30 min)
- **Task 10**: tests/oracle.json (if llm-judge) (20 min)

### Phase 4: Validation & Documentation (45 minutes)
- **Task 11**: gap_strategy.md (15 min)
- **Task 12**: Run oracle validation (15 min)
- **Task 13**: Debug/fix if needed (10 min buffer)
- **Task 14**: Create submission ZIP (5 min)

---

## Recommended Task Design

### Domain Selection: **Code/SWE**
**Rationale**: Most straightforward to verify, clear partial scoring, easy to source real bugs

### Task Pattern: Multi-Bug Repository Fix
**Structure**: 6-10 independent bugs across different modules in a single repository

**Why this creates gap**:
- **Single-agent struggles**: Must context-switch between modules, loses track of bugs, may timeout, incomplete coverage
- **Multi-agent succeeds**: Each agent owns 1 bug with focused context, parallel execution, synthesizer verifies all bugs fixed

### Suggested Data Source
- GitHub issues from popular open-source projects (Django, Flask, FastAPI, etc.)
- Look for milestone with 6-12 independent bugs
- Example: https://github.com/pallets/flask/milestone

---

## Detailed Task Breakdown

### Task 1: Setup Environment (10 min)

```bash
# Ensure Docker is running
docker --version

# Clone Harbor
cd /home/shedenbright/Desktop/Projects/swambentask
git clone https://github.com/harbor-framework/harbor.git

# Create task directory
mkdir -p my-swarm-task/{environment/input_artifacts,tests,solution}
cd my-swarm-task
```

**Checkpoint**: Harbor cloned, task directory created

---

### Task 2: Domain Selection & Task Design (35 min)

**Action Items**:
1. Choose 6-10 real GitHub issues from a single repository
2. Verify issues are independent (different modules/files)
3. Document expected fixes for each bug
4. Design verification strategy (what tests to run, what to check)

**Selection Criteria**:
- ✅ Bugs are in different modules
- ✅ Each has clear success criteria
- ✅ Repository has existing test suite
- ✅ Fixes don't conflict with each other
- ✅ Can verify fixes automatically

**Output**: 
- List of 6-10 bugs with GitHub issue links
- Module/file mapping for each bug
- Expected fix summary for each
- Verification approach

---

### Task 3: Create instruction.md (20 min)

**Template Structure**:
```markdown
# Task: Fix Multiple Bugs in [Repository Name]

## Background
[1-2 paragraphs about the repository and bug context]

## Input
- Repository cloned at: `/workspace/repo-name`
- Bug list is documented in this instruction
- Each bug includes issue number and description

## Bugs to Fix

### Bug 1: [Title] (Issue #XXX)
Description: [Clear description]
Location: [Module/file hint]
Expected: [What should happen after fix]

[Repeat for each bug]

## Required Output
- All fixes must be applied to the repository at `/workspace/repo-name`
- Changes should be committed to git
- A summary file must be created at `/logs/agent/fix_summary.json` with format:
  ```json
  {
    "bugs_fixed": ["issue_number", ...],
    "files_modified": ["path/to/file", ...],
    "summary": "Brief description of changes"
  }
  ```

## Success Criteria
- Each bug fix passes its related tests
- No existing tests are broken
- Code follows repository style guidelines
- All changes are properly committed

## Constraints
- Do not modify test files unless required for the fix
- Preserve existing functionality
- Fixes must be minimal and targeted
```

**Checkpoint**: instruction.md is role-neutral, clear, complete

---

### Task 4: Create task.toml (10 min)

**Template**:
```toml
[task]
name = "swarmbench/multi-bug-fix-[repo-name]"
description = "Fix [N] independent bugs across [repository]: [list bug titles]."

[metadata]
verifier_type = "executable"  # or "llm-judge" if output is open-ended
domain = "code-swe"
coordination_pattern = "fan-out-synthesize"
human_solving_hours_estimate = [N * 0.5 to 1.5 hours]
human_solving_hours_justification = "[N] bugs: [X] simple (~30min each), [Y] moderate (~1h each), [Z] complex (~1.5h each). Total [sum]h for experienced developer."
estimated_sub_agents = [N + 1]  # one per bug + synthesizer
input_token_estimate = [repo_size * 4 + context]
reference_link = "https://github.com/[owner]/[repo]/milestone/[N]"
why_multi_agent = "Repository has [size] files across [N] modules. [N] bugs are distributed across different subsystems. Single agent must sequentially explore each bug, losing context. Parallel sub-agents can focus on one bug each, then synthesizer validates no conflicts."

[agent]
timeout_sec = 600

[verifier]
timeout_sec = 300

[environment]
cpus = 2
memory_mb = 4096
build_timeout_sec = 600
```

**Checkpoint**: All required fields filled with reasonable estimates

---

### Task 5: Create decomposition.yaml (20 min)

**Template**:
```yaml
coordination_pattern: fan-out-synthesize

sub_tasks:
  - id: fix_bug_[issue_number_1]
    description: >
      Fix [bug title]. The issue is [specific description].
      Locate the bug in [module/file area], implement the fix,
      and ensure related tests pass. Create a summary of changes made.
    depends_on: []
    parallel_group: fix

  - id: fix_bug_[issue_number_2]
    description: >
      Fix [bug title]. [Details...]
    depends_on: []
    parallel_group: fix

  # [Repeat for each bug]

  - id: synthesize_and_verify
    description: >
      Review all bug fixes from parallel agents. Verify that:
      1. All bugs have been addressed
      2. No fixes conflict with each other
      3. All tests pass
      4. Required output file is properly formatted
      Merge all changes and create the final fix_summary.json.
    depends_on:
      - fix_bug_[issue_number_1]
      - fix_bug_[issue_number_2]
      # [List all bug fix tasks]
    parallel_group: synthesize
```

**Checkpoint**: Each sub-task has clear ownership and expected output

---

### Task 6: Create environment/Dockerfile (15 min)

**Template for Python/Django/Flask project**:
```dockerfile
FROM python:3.11-slim

WORKDIR /workspace

# Install system dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    git \
    curl \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Clone the target repository at specific commit/tag
RUN git clone https://github.com/[owner]/[repo].git /workspace/repo-name \
    && cd /workspace/repo-name \
    && git checkout [commit-hash-or-tag]

# Install project dependencies
WORKDIR /workspace/repo-name
RUN pip install --no-cache-dir -e . \
    && pip install --no-cache-dir pytest pytest-cov

# Create required directories
RUN mkdir -p /logs/agent /logs/verifier

WORKDIR /workspace
```

**Key Points**:
- Clone repo at stable commit (not main/master)
- Install all dependencies needed to run tests
- Don't copy solution files
- Create /logs directories

**Checkpoint**: Dockerfile builds successfully

---

### Task 7: Create solution/solve.sh (25 min)

**For executable verifier**:
```bash
#!/bin/bash
set -e

cd /workspace/repo-name

# Fix Bug 1
# [Apply specific code changes]
git add [files]
git commit -m "Fix: [bug description]"

# Fix Bug 2
# [Apply specific code changes]
git add [files]
git commit -m "Fix: [bug description]"

# [Repeat for each bug]

# Run tests to verify
pytest [test paths]

# Create required output
mkdir -p /logs/agent
cat > /logs/agent/fix_summary.json <<EOF
{
  "bugs_fixed": ["issue_1", "issue_2", ...],
  "files_modified": ["path/to/file1", "path/to/file2", ...],
  "summary": "Fixed [N] bugs: [brief list]"
}
EOF
```

**For llm-judge verifier**:
```bash
#!/bin/bash
set -e

# Copy pre-written oracle answer
mkdir -p /logs/agent
cp /solution/oracle.json /logs/agent/output.json
```

**Checkpoint**: Oracle solution implements all fixes correctly

---

### Task 8: Create tests/test.sh (10 min)

**For executable verifier**:
```bash
#!/bin/bash
set -e

python3 /tests/verify.py 2>&1 | tee /logs/verifier/test-output.log
exit_code=$?
set -e

if [ ! -f /logs/verifier/reward.txt ]; then
  if [ "${exit_code}" -eq 0 ]; then
    echo 1 > /logs/verifier/reward.txt
  else
    echo 0 > /logs/verifier/reward.txt
  fi
fi

exit "${exit_code}"
```

**For llm-judge**:
```bash
#!/bin/bash
set -e

python3 /tests/judge.py
```

**Checkpoint**: test.sh calls verifier and ensures reward.txt exists

---

### Task 9: Create tests/verify.py (30 min for executable) or tests/judge.py (30 min for llm-judge)

**Option A: Executable Verifier (Recommended for Code/SWE)**

```python
#!/usr/bin/env python3
"""
Verifier for multi-bug fix task
Checks that bugs are fixed and tests pass
"""
import json
import subprocess
import sys
from pathlib import Path

def add_check(name, passed, weight):
    """Add a check and update score"""
    global score, checks
    checks.append((name, passed, weight))
    if passed:
        score += weight

# Initialize
score = 0.0
checks = []
REPO_PATH = Path("/workspace/repo-name")
OUTPUT_PATH = Path("/logs/agent/fix_summary.json")

# Check 1: Output file exists and is valid JSON (10%)
try:
    if OUTPUT_PATH.exists():
        output_data = json.loads(OUTPUT_PATH.read_text())
        add_check("output_file_valid", True, 0.1)
    else:
        add_check("output_file_valid", False, 0.1)
        output_data = {}
except:
    add_check("output_file_valid", False, 0.1)
    output_data = {}

# Check 2-N: Test each bug fix (equal weight for remaining 90%)
bug_weight = 0.9 / [NUMBER_OF_BUGS]

# Bug 1: [Test specific fix]
try:
    # Run specific test for this bug
    result = subprocess.run(
        ["pytest", "[test_path_for_bug_1]", "-v"],
        cwd=REPO_PATH,
        capture_output=True,
        timeout=30
    )
    add_check("bug_1_fixed", result.returncode == 0, bug_weight)
except:
    add_check("bug_1_fixed", False, bug_weight)

# [Repeat for each bug]

# Write results
Path("/logs/verifier").mkdir(parents=True, exist_ok=True)
Path("/logs/verifier/reward.txt").write_text(str(round(score, 4)))

# Print summary
print(f"\n{'='*60}")
print(f"VERIFICATION RESULTS: {score:.2%}")
print(f"{'='*60}")
for name, passed, weight in checks:
    status = "✓ PASS" if passed else "✗ FAIL"
    print(f"{status} {name}: {weight:.2%}")
print(f"{'='*60}\n")

sys.exit(0 if score >= 0.95 else 1)
```

**Option B: LLM Judge (For open-ended tasks)**

```python
#!/usr/bin/env python3
"""
LLM Judge for evaluating agent output quality
"""
import json
import os
from pathlib import Path
import google.generativeai as genai

# Configure Gemini
genai.configure(api_key=os.environ.get("GEMINI_API_KEY", "YOUR_KEY"))
model = genai.GenerativeModel('gemini-1.5-pro')

# Load outputs
agent_output = Path("/logs/agent/output.json").read_text()
oracle_output = Path("/tests/oracle.json").read_text()

# Judge prompt
prompt = f"""
You are evaluating an agent's solution to a multi-bug fix task.

ORACLE SOLUTION:
{oracle_output}

AGENT SOLUTION:
{agent_output}

Evaluate the agent solution on these criteria:
1. Bug Coverage (40%): How many bugs were addressed?
2. Fix Quality (40%): Are fixes correct and complete?
3. Documentation (20%): Is output clear and complete?

Provide:
- Score from 0.0 to 1.0
- Justification for each criterion

Format your response as JSON:
{{
  "bug_coverage_score": 0.0-1.0,
  "fix_quality_score": 0.0-1.0,
  "documentation_score": 0.0-1.0,
  "overall_score": 0.0-1.0,
  "justification": "explanation"
}}
"""

# Get judgment
response = model.generate_content(prompt)
judgment = json.loads(response.text)

# Write reward
score = judgment["overall_score"]
Path("/logs/verifier").mkdir(parents=True, exist_ok=True)
Path("/logs/verifier/reward.txt").write_text(str(round(score, 4)))
Path("/logs/verifier/judgment.json").write_text(json.dumps(judgment, indent=2))

print(f"Score: {score}")
print(f"Justification: {judgment['justification']}")
```

**Checkpoint**: Verifier implements partial scoring and writes reward.txt

---

### Task 10: Create gap_strategy.md (15 min)

**Template**:
```markdown
# Gap Strategy

## Why Single-Agent Should Struggle

- **Number of artifacts**: [N] bugs across [M] modules spanning [X] files
- **Estimated input size**: [size] tokens for full repository context
- **Coverage pressure**: Must track [N] separate issues, remember each fix context
- **Reconciliation pressure**: Must ensure no conflicts between fixes
- **Expected failure mode**:
  - Incomplete coverage: Single agent likely misses 2-4 bugs due to context loss
  - Sequential bottleneck: 10min/bug × [N] bugs = timeout risk
  - Attention degradation: Later bugs get less thorough treatment
  - Verification gaps: May forget to run all relevant tests

## Why Multi-Agent Should Succeed

- **Natural subproblems**: Each bug is independent, different module/file
- **Sub-agent ownership plan**: [N] parallel agents, each owns exactly one bug with full focus
- **Reducer strategy**: Synthesizer agent verifies:
  - All [N] bugs addressed
  - No merge conflicts
  - All tests pass
  - Output file complete
- **Why final synthesis is verifiable**: 
  - Test suite provides objective pass/fail per bug
  - Git history shows all changes
  - Output JSON lists all fixed bugs

## Expected Score Pattern

- **Oracle expected score**: 1.0 (all bugs fixed correctly)
- **Single-agent expected score**: 0.40-0.60 (fixes 4-6 out of [N] bugs)
- **Multi-agent expected score**: 0.85-1.0 (fixes [N-1] to [N] bugs)
- **Target gap**: 40+ percentage points

### Gap Drivers
1. **Parallel efficiency**: Multi-agent completes in ~10min vs single-agent 60min+ sequential
2. **Context preservation**: Each sub-agent maintains perfect focus on one bug
3. **Verification completeness**: Synthesizer catches missed bugs before submission

## Oracle Validation

- **Oracle run completed**: [yes/no]
- **Oracle reward**: [score from Harbor run]
- **Notes**: [Any issues encountered and how resolved]
```

**Checkpoint**: Gap strategy clearly explains expected 40-point gap

---

### Task 11: Run Oracle Validation (15 min)

**Commands**:
```bash
cd /home/shedenbright/Desktop/Projects/swambentask/harbor

# Ensure Docker is running
docker ps

# Run oracle
uv run harbor run \
  -p /home/shedenbright/Desktop/Projects/swambentask/my-swarm-task \
  -a oracle \
  -k 1 \
  -n 1 \
  --job-name "oracle" \
  --jobs-dir /home/shedenbright/Desktop/Projects/swambentask/my-swarm-task/execution_logs \
  --quiet

# Check results
cat /home/shedenbright/Desktop/Projects/swambentask/my-swarm-task/execution_logs/oracle/*/logs/verifier/reward.txt
```

**Expected Output**: `1.0` or `1`

**Checkpoint**: Oracle scores 1.0

---

### Task 12: Debug and Fix Oracle Failures (10 min buffer)

**If oracle doesn't score 1.0, check**:

1. **Dockerfile build fails**:
   - Check syntax
   - Verify base image exists
   - Check dependencies are installable

2. **Solution fails**:
   - Run solve.sh manually in container
   - Check file paths
   - Verify git commands work
   - Check output file is created

3. **Verifier fails**:
   - Check Python syntax
   - Verify file paths match
   - Run verify.py manually
   - Check reward.txt is written

4. **Tests don't pass**:
   - Verify repository state
   - Check test commands
   - Review oracle solution logic

**Debug workflow**:
```bash
# Build container manually
cd my-swarm-task
docker build -t test-task environment/

# Run container interactively
docker run -it --rm test-task bash

# Inside container, test solution
cd /workspace
bash /solution/solve.sh

# Test verifier
bash /tests/test.sh
cat /logs/verifier/reward.txt
```

**Checkpoint**: All issues resolved, oracle scores 1.0

---

### Task 13: Create Submission ZIP (5 min)

**Structure**:
```
my-swarm-task/
├── instruction.md
├── task.toml
├── decomposition.yaml
├── gap_strategy.md
├── environment/
│   └── Dockerfile
├── tests/
│   ├── test.sh
│   └── verify.py (or judge.py + oracle.json)
└── solution/
    └── solve.sh (+ oracle.json if llm-judge)
```

**Commands**:
```bash
cd /home/shedenbright/Desktop/Projects/swambentask

# Remove execution logs if present
rm -rf my-swarm-task/execution_logs

# Verify structure
tree my-swarm-task

# Create ZIP
zip -r swarm-task-submission.zip my-swarm-task/

# Verify ZIP contents
unzip -l swarm-task-submission.zip
```

**Final Checklist**:
- ✅ instruction.md is role-neutral
- ✅ decomposition.yaml has coordination_pattern
- ✅ task.toml has all required fields
- ✅ environment/Dockerfile is present
- ✅ tests/test.sh is present (mandatory)
- ✅ tests/verify.py or judge.py is present
- ✅ solution/solve.sh is present (mandatory)
- ✅ gap_strategy.md reports oracle score 1.0
- ✅ No execution_logs/ included
- ✅ No API keys or credentials included

**Checkpoint**: Submission ZIP ready for upload

---

## Risk Mitigation

### High-Risk Items
1. **Oracle doesn't score 1.0**: Reserve 30min buffer for debugging
2. **Dockerfile build timeout**: Use lightweight base images, cache layers
3. **Repository too large**: Choose smaller repos (< 50K lines)
4. **Tests are flaky**: Use stable commits, pin dependencies

### Time Buffers
- Built-in: 15 minutes across phases
- If ahead of schedule: Add more bugs for stronger task
- If behind: Reduce from 10 bugs to 6 bugs minimum

---

## Success Criteria

### Minimum Viable Submission
- ✅ 6 independent bugs
- ✅ Clear multi-agent decomposition
- ✅ Executable verifier with partial scoring
- ✅ Oracle scores 1.0
- ✅ All mandatory files present

### Strong Submission
- ✅ 8-10 independent bugs
- ✅ Real-world repository with active issues
- ✅ Comprehensive verifier checking all aspects
- ✅ Clear gap strategy with concrete numbers
- ✅ Well-documented decomposition

---

## Quick Reference

### File Requirements
| File | Mandatory | Verifier Type |
|------|-----------|---------------|
| instruction.md | ✅ Always | All |
| task.toml | ✅ Always | All |
| decomposition.yaml | ✅ Always | All |
| gap_strategy.md | ✅ Always | All |
| environment/Dockerfile | ✅ Always | All |
| tests/test.sh | ✅ Always | All |
| tests/verify.py | ✅ | Executable only |
| tests/judge.py | ✅ | LLM-judge only |
| tests/oracle.json | ✅ | LLM-judge only |
| solution/solve.sh | ✅ Always | All |
| solution/oracle.json | ✅ | LLM-judge only |

### Commands Reference
```bash
# Clone Harbor
git clone https://github.com/harbor-framework/harbor.git

# Run oracle
uv run harbor run -p /path/to/task -a oracle -k 1 -n 1 --job-name oracle --jobs-dir /path/to/task/execution_logs --quiet

# Check reward
cat execution_logs/oracle/*/logs/verifier/reward.txt

# Create ZIP
zip -r submission.zip my-swarm-task/
```

---

## Timeline Checkpoints

- **T+45min**: Domain selected, task designed, Harbor setup complete
- **T+135min**: All core files created (instruction, task.toml, decomposition, Dockerfile, solution)
- **T+195min**: Verification system complete (test.sh, verify.py)
- **T+210min**: gap_strategy.md written
- **T+225min**: Oracle validation complete with score 1.0
- **T+240min**: Submission ZIP created and ready

---

## Next Steps

1. Start with Task 1: Setup environment
2. Focus on Task 2: Choose domain and source bugs
3. Follow tasks sequentially through core files
4. Test early and often during verification phase
5. Reserve final hour for validation and debugging

**Let's begin implementation!**
