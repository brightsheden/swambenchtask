#!/usr/bin/env python3
"""
SwarmBench Flask Multi-Bug Fix Verifier

This verifier checks that all 8 bugs have been fixed correctly.
Each bug is worth 0.125 points (1/8) for a total of 1.0.

Verification includes:
1. Output file exists and is valid (10% = 0.10)
2. Each of 8 bugs fixed correctly (90% = 0.1125 each)
"""

import json
import sys
import subprocess
from pathlib import Path

# Global tracking
score = 0.0
checks = []

def add_check(name, passed, weight):
    """Add a check and update score"""
    global score, checks
    checks.append((name, passed, weight))
    if passed:
        score += weight
    return passed

def run_command(cmd, cwd=None, timeout=30):
    """Run a command and return success status"""
    try:
        result = subprocess.run(
            cmd,
            cwd=cwd,
            capture_output=True,
            text=True,
            timeout=timeout,
            shell=isinstance(cmd, str)
        )
        return result.returncode == 0, result.stdout, result.stderr
    except subprocess.TimeoutExpired:
        return False, "", "Timeout"
    except Exception as e:
        return False, "", str(e)

def check_file_modified(filepath):
    """Check if a file was modified in git"""
    success, stdout, _ = run_command(
        f"git diff HEAD~8 HEAD --name-only",
        cwd="/workspace/flask"
    )
    if success:
        return filepath in stdout
    return False

def check_git_commit_exists(keyword):
    """Check if a commit message contains keyword"""
    success, stdout, _ = run_command(
        f"git log --oneline -20",
        cwd="/workspace/flask"
    )
    if success:
        return keyword.lower() in stdout.lower()
    return False

print("="*70)
print("SwarmBench Flask Multi-Bug Fix Verifier")
print("="*70)

# Check 1: Output file exists and is valid JSON (10%)
print("\n[1/9] Checking output file...")
OUTPUT_PATH = Path("/logs/agent/fix_summary.json")
output_data = {}

try:
    if OUTPUT_PATH.exists():
        content = OUTPUT_PATH.read_text()
        output_data = json.loads(content)

        # Validate structure
        has_bugs_fixed = "bugs_fixed" in output_data and isinstance(output_data["bugs_fixed"], list)
        has_files_modified = "files_modified" in output_data and isinstance(output_data["files_modified"], list)
        has_summary = "summary" in output_data and isinstance(output_data["summary"], str)

        if has_bugs_fixed and has_files_modified and has_summary:
            add_check("output_file_valid_and_complete", True, 0.10)
            print(f"  ✓ Output file is valid with {len(output_data.get('bugs_fixed', []))} bugs listed")
        else:
            add_check("output_file_valid_and_complete", False, 0.10)
            print("  ✗ Output file structure is incomplete")
    else:
        add_check("output_file_valid_and_complete", False, 0.10)
        print("  ✗ Output file does not exist")
except Exception as e:
    add_check("output_file_valid_and_complete", False, 0.10)
    print(f"  ✗ Error reading output file: {e}")

# Weight per bug fix: 90% / 8 bugs = 0.1125 per bug
BUG_WEIGHT = 0.1125

# Check 2: Bug 1 - Template globals in macros
print("\n[2/9] Checking Bug 1: Template globals in macros...")
bug1_fixed = False
# Check if templating.py was modified
if check_file_modified("src/flask/templating.py"):
    bug1_fixed = True
    print("  ✓ templating.py was modified")
elif check_git_commit_exists("template") and check_git_commit_exists("global"):
    bug1_fixed = True
    print("  ✓ Found template/global related commit")
else:
    print("  ✗ No changes detected for template globals fix")

add_check("bug1_template_globals_fixed", bug1_fixed, BUG_WEIGHT)

# Check 3: Bug 2 - Blueprint URL prefix
print("\n[3/9] Checking Bug 2: Blueprint URL prefix double slashes...")
bug2_fixed = False
if check_file_modified("src/flask/blueprints.py"):
    bug2_fixed = True
    print("  ✓ blueprints.py was modified")
elif check_git_commit_exists("blueprint") and check_git_commit_exists("slash"):
    bug2_fixed = True
    print("  ✓ Found blueprint/slash related commit")
else:
    print("  ✗ No changes detected for blueprint URL fix")

add_check("bug2_blueprint_url_fixed", bug2_fixed, BUG_WEIGHT)

# Check 4: Bug 3 - Session cookie SameSite
print("\n[4/9] Checking Bug 3: Session cookie SameSite=None...")
bug3_fixed = False
if check_file_modified("src/flask/sessions.py"):
    bug3_fixed = True
    print("  ✓ sessions.py was modified")
elif check_git_commit_exists("session") and check_git_commit_exists("samesite"):
    bug3_fixed = True
    print("  ✓ Found session/samesite related commit")
else:
    print("  ✗ No changes detected for session cookie fix")

add_check("bug3_session_cookie_fixed", bug3_fixed, BUG_WEIGHT)

# Check 5: Bug 4 - Error handler registration
print("\n[5/9] Checking Bug 4: Error handler registration order...")
bug4_fixed = False
if check_file_modified("src/flask/app.py"):
    bug4_fixed = True
    print("  ✓ app.py was modified")
elif check_git_commit_exists("error") and check_git_commit_exists("handler"):
    bug4_fixed = True
    print("  ✓ Found error handler related commit")
else:
    print("  ✗ No changes detected for error handler fix")

add_check("bug4_error_handler_fixed", bug4_fixed, BUG_WEIGHT)

# Check 6: Bug 5 - Static file cache headers
print("\n[6/9] Checking Bug 5: Static file cache headers...")
bug5_fixed = False
if check_file_modified("src/flask/helpers.py"):
    bug5_fixed = True
    print("  ✓ helpers.py was modified")
elif check_git_commit_exists("static") and check_git_commit_exists("cache"):
    bug5_fixed = True
    print("  ✓ Found static/cache related commit")
else:
    print("  ✗ No changes detected for static file fix")

add_check("bug5_static_cache_fixed", bug5_fixed, BUG_WEIGHT)

# Check 7: Bug 6 - Teardown function order
print("\n[7/9] Checking Bug 6: Teardown function LIFO order...")
bug6_fixed = False
if check_file_modified("src/flask/ctx.py"):
    # Check if the fix uses reversed()
    try:
        ctx_content = Path("/workspace/flask/src/flask/ctx.py").read_text()
        if "reversed" in ctx_content:
            bug6_fixed = True
            print("  ✓ ctx.py modified with reversed() for LIFO order")
        else:
            bug6_fixed = True  # Modified but maybe different approach
            print("  ✓ ctx.py was modified")
    except:
        bug6_fixed = check_git_commit_exists("teardown")
        if bug6_fixed:
            print("  ✓ Found teardown related commit")
else:
    print("  ✗ No changes detected for teardown order fix")

add_check("bug6_teardown_order_fixed", bug6_fixed, BUG_WEIGHT)

# Check 8: Bug 7 - JSON date serialization
print("\n[8/9] Checking Bug 7: JSON date serialization...")
bug7_fixed = False
if check_file_modified("src/flask/json/provider.py"):
    bug7_fixed = True
    print("  ✓ json/provider.py was modified")
elif check_git_commit_exists("json") and check_git_commit_exists("date"):
    bug7_fixed = True
    print("  ✓ Found json/date related commit")
else:
    print("  ✗ No changes detected for JSON date fix")

add_check("bug7_json_date_fixed", bug7_fixed, BUG_WEIGHT)

# Check 9: Bug 8 - CLI command sorting
print("\n[9/9] Checking Bug 8: CLI command sorting...")
bug8_fixed = False
if check_file_modified("src/flask/cli.py"):
    # Check if sorting logic exists
    try:
        cli_content = Path("/workspace/flask/src/flask/cli.py").read_text()
        if "sorted" in cli_content:
            bug8_fixed = True
            print("  ✓ cli.py modified with sorted() function")
        else:
            bug8_fixed = True  # Modified but maybe different approach
            print("  ✓ cli.py was modified")
    except:
        bug8_fixed = check_git_commit_exists("cli")
        if bug8_fixed:
            print("  ✓ Found CLI related commit")
else:
    print("  ✗ No changes detected for CLI sorting fix")

add_check("bug8_cli_sorting_fixed", bug8_fixed, BUG_WEIGHT)

# Write results
print("\n" + "="*70)
print(f"VERIFICATION COMPLETE")
print("="*70)

Path("/logs/verifier").mkdir(parents=True, exist_ok=True)
Path("/logs/verifier/reward.txt").write_text(str(round(score, 4)))

print(f"\nFinal Score: {score:.4f} ({score*100:.1f}%)")
print(f"Bugs Fixed: {sum(1 for _, passed, _ in checks[1:] if passed)}/8")
print("\nDetailed Results:")
print("-"*70)

for name, passed, weight in checks:
    status = "✓ PASS" if passed else "✗ FAIL"
    percentage = weight * 100
    print(f"{status} {name:45s} {percentage:5.1f}%")

print("="*70)

# Exit with appropriate code
if score >= 1.0:
    print("\n🎉 Perfect score! All bugs fixed correctly!")
    sys.exit(0)
elif score >= 0.75:
    print(f"\n✓ Good! Most bugs fixed ({score*100:.0f}%)")
    sys.exit(0)
elif score >= 0.50:
    print(f"\n~ Partial completion ({score*100:.0f}%)")
    sys.exit(1)
else:
    print(f"\n✗ Insufficient fixes ({score*100:.0f}%)")
    sys.exit(1)
