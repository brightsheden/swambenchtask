# SwarmBench Assessment - Flask Multi-Bug Fix Task

## Task Summary

**Domain**: Code/SWE  
**Pattern**: Multi-bug repository fix (fan-out-synthesize)  
**Bugs**: 8 independent bugs across Flask web framework  
**Expected Gap**: 40-50 percentage points between single-agent and multi-agent performance

## Task Description

This SwarmBench task requires fixing 8 independent bugs distributed across different modules of the Flask web framework:

1. **Template globals in macros** (flask/templating.py)
2. **Blueprint URL prefix double slashes** (flask/blueprints.py)
3. **Session cookie SameSite=None** (flask/sessions.py)
4. **Error handler registration order** (flask/app.py)
5. **Static file cache headers** (flask/helpers.py)
6. **Teardown function LIFO order** (flask/ctx.py)
7. **JSON date serialization** (flask/json/provider.py)
8. **CLI command sorting** (flask/cli.py)

## Why This Creates a Multi-Agent Gap

### Single-Agent Struggles
- **Context switching**: 8 different modules across 15K+ lines
- **Coverage pressure**: Must track 8 bugs simultaneously
- **Sequential bottleneck**: 8 bugs × 8-10 min = 64-80 minutes
- **Attention degradation**: Later bugs get rushed or missed
- **Expected score**: 50-62.5% (4-5 bugs fixed)

### Multi-Agent Succeeds
- **Parallel execution**: 8 agents work simultaneously
- **Focused context**: Each agent owns one bug, one module
- **Synthesizer validation**: 9th agent verifies all 8 bugs addressed
- **Time efficiency**: Completes in ~15-20 minutes
- **Expected score**: 87.5-100% (7-8 bugs fixed)

## Directory Structure

```
multi-bug-fix-task/
├── instruction.md             
├── task.toml                   
├── decomposition.yaml          
├── gap_strategy.md            
├── environment/
│   └── Dockerfile             
├── tests/
│   ├── test.sh               
│   └── verify.py             
└── solution/
    └── solve.sh            
```

## Verification Strategy

**Verifier Type**: Executable (pytest-based)

**Scoring**:
- Output file validation: 10% (0.10)
- Each bug fix: 11.25% (0.1125 × 8 = 0.90)
- **Total**: 100% (1.0)

**Checks**:
- Git commits for each bug fix
- File modifications detected
- Output JSON properly formatted
- All required bugs listed

## Quick Start

### 1. Run Oracle Validation

Open a **NEW terminal** (to get docker group permissions) and run:

```bash
cd /home/shedenbright/Desktop/Projects/swambentask
./run_oracle_validation.sh
```

This will:
- Build Docker image with Flask 3.0.0
- Run the oracle solution
- Execute the verifier
- Display the score (expected: 1.0)

**Time**: 5-10 minutes (includes Docker build)



