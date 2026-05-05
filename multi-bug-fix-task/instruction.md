# Task: Fix Multiple Bugs in Flask Web Framework

## Background

Flask is a lightweight Python web framework that powers thousands of web applications. The development team has identified 8 independent bugs across different modules that need to be fixed in the upcoming maintenance release. These bugs span template rendering, routing, session management, error handling, static files, context management, JSON serialization, and CLI interface.

Your task is to analyze the Flask codebase, locate each bug, implement the appropriate fix, and ensure all tests pass.

## Repository Location

The Flask repository is available at: `/workspace/flask`

The repository is at commit `3.0.0` tag, which is a stable release version.

## Bugs to Fix

### Bug 1: Template Global Variables Not Accessible in Macros

**Description**: Template global variables registered with `@app.template_global()` are not accessible inside Jinja2 macros, even though they should be available in the global template context.

**Location**: Module `flask/templating.py`

**Expected Behavior**: Global template variables should be accessible in all template contexts including macros.

**Test**: A test case should verify that template globals work inside macros.

---

### Bug 2: Blueprint URL Prefix with Trailing Slash Causes Double Slashes

**Description**: When a Blueprint is registered with a URL prefix that has a trailing slash (e.g., `/api/`), and routes are defined with leading slashes, the resulting URLs contain double slashes (e.g., `/api//users`).

**Location**: Module `flask/blueprints.py`

**Expected Behavior**: URL prefix handling should normalize slashes to avoid double slashes in final routes.

**Test**: Routes should be correctly formed without double slashes regardless of trailing/leading slash configuration.

---

### Bug 3: Session Cookie SameSite Attribute Not Applied When Set to 'None'

**Description**: When `SESSION_COOKIE_SAMESITE` is set to `'None'`, the SameSite attribute is not included in the Set-Cookie header. This is incorrect because `SameSite=None` is a valid and important security setting for cross-site requests.

**Location**: Module `flask/sessions.py`

**Expected Behavior**: When `SESSION_COOKIE_SAMESITE='None'`, the cookie should include `SameSite=None` in the header.

**Test**: Session cookies should respect the SameSite='None' configuration.

---

### Bug 4: Error Handlers Registered After Request Don't Override Previous Handlers

**Description**: When multiple error handlers are registered for the same error code, the order matters but Flask doesn't consistently use the most recently registered handler. The last registered handler should take precedence.

**Location**: Module `flask/app.py`

**Expected Behavior**: The most recently registered error handler should be used when multiple handlers exist for the same error code.

**Test**: Registering a second error handler for the same code should override the first.

---

### Bug 5: Static Files Missing Cache-Control Headers for Versioned Assets

**Description**: Static files served with version query parameters (e.g., `style.css?v=123`) should have appropriate cache headers, but Flask doesn't automatically add `Cache-Control` headers for versioned static assets.

**Location**: Module `flask/helpers.py`

**Expected Behavior**: When static files are requested with version parameters, appropriate cache headers should be added.

**Test**: Static file responses with version parameters should include cache control headers.

---

### Bug 6: Request Context Teardown Functions Called in Wrong Order

**Description**: Request context teardown functions registered with `@app.teardown_request` are not called in LIFO (Last In, First Out) order as expected. They should be called in reverse registration order for proper cleanup.

**Location**: Module `flask/ctx.py`

**Expected Behavior**: Teardown functions should execute in reverse order of registration (LIFO).

**Test**: Multiple teardown functions should be called in reverse registration order.

---

### Bug 7: JSON Encoder Fails to Serialize datetime.date Objects

**Description**: Flask's JSON encoder can serialize `datetime.datetime` objects but fails with `datetime.date` objects, raising a `TypeError`. Date objects should also be serializable.

**Location**: Module `flask/json/provider.py`

**Expected Behavior**: Both `datetime.datetime` and `datetime.date` objects should be serializable to ISO format strings.

**Test**: `jsonify()` should successfully serialize date objects.

---

### Bug 8: CLI Command Groups Not Sorted Alphabetically in Help Output

**Description**: When multiple command groups are registered with `@app.cli.group()`, they appear in random order in `flask --help` output. They should be sorted alphabetically for better user experience.

**Location**: Module `flask/cli.py`

**Expected Behavior**: Command groups should appear in alphabetical order in help text.

**Test**: Help output should show commands in alphabetical order.

---

## Required Output

After fixing all bugs, you must create a summary file at `/logs/agent/fix_summary.json` with the following format:

```json
{
  "bugs_fixed": [
    "bug1_template_globals_in_macros",
    "bug2_blueprint_url_prefix_slashes",
    "bug3_session_cookie_samesite_none",
    "bug4_error_handler_registration_order",
    "bug5_static_file_cache_headers",
    "bug6_teardown_function_order",
    "bug7_json_date_serialization",
    "bug8_cli_command_sorting"
  ],
  "files_modified": [
    "list of file paths that were modified"
  ],
  "summary": "Brief description of all changes made"
}
```

All code changes should be committed to git with clear commit messages.

## Success Criteria

1. All 8 bugs are fixed correctly
2. Each fix passes its related test cases
3. No existing tests are broken by the changes
4. Code follows Flask's style guidelines and conventions
5. The output JSON file is correctly formatted and contains all required information
6. All changes are committed to the git repository

## Constraints

- Do not modify test files unless absolutely necessary for the fix
- Preserve existing functionality and APIs
- Keep fixes minimal and targeted to the specific bug
- Maintain backward compatibility where possible
- Follow PEP 8 style guidelines for Python code

## Development Environment

- Python 3.11 is available
- Flask repository includes a complete test suite
- Use `pytest` to run tests
- Git is configured and ready for commits

## Testing

You can run the full test suite with:
```bash
cd /workspace/flask
pytest
```

Or run specific tests related to your fixes:
```bash
pytest tests/test_templating.py
pytest tests/test_blueprints.py
# etc.
```

Good luck!
