# Examples

This directory contains sample projects to demonstrate the Python Dependency Auditor.

## Sample Project

The `sample_project/` directory contains a simple Python application with:

- **requirements.txt**: List of dependencies including some intentional issues:
  - A non-existent package (will be flagged as missing)
  - Version-pinned packages
  - Version range specifications

- **app.py**: Sample application that:
  - Uses packages from requirements.txt
  - Imports packages NOT in requirements.txt (click, pytest)
  - Demonstrates the tool's import scanning capability

## Running the Example

```bash
# From the repository root
cd examples/sample_project

# Run the audit
dep-audit .

# Generate HTML report
dep-audit . --format html

# Show recommendations
dep-audit . --show-recommendations
```

## Expected Output

The audit should detect:

1. **Missing Package**: `nonexistent-package` (doesn't exist)
2. **Imports Without Requirements**: `click` and `pytest` (used but not in requirements.txt)
3. Possibly **Outdated Packages**: Depending on when you run it

## Using This Example

You can use this example to:
- Test the tool's functionality
- Understand the report formats
- Learn how to interpret the results
- Demonstrate the tool to others
