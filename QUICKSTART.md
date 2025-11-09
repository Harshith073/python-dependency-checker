# Quick Start Guide

Get started with Python Dependency Auditor in 5 minutes!

## Installation

```bash
# Clone the repository
git clone https://github.com/yourusername/python-dependency-checker.git
cd python-dependency-checker

# Install the tool
pip install -e .
```

## First Audit

```bash
# Audit your current project
dep-audit

# Or specify a project path
dep-audit /path/to/your/project
```

## Understanding the Output

The tool will show you:

### Summary Statistics
```
Total Requirements: 25
Missing Packages: 2        ← Packages in requirements but not installed
Outdated Packages: 5       ← Packages with newer versions available
Version Conflicts: 1       ← Installed version doesn't match requirements
Imports Without Requirements: 3  ← Used in code but not in requirements.txt
```

### Issue Categories

1. **Missing Packages** ❌ - Critical! Your code won't run
2. **Version Conflicts** ⚠️ - Critical! Wrong version installed
3. **Outdated Packages** 📦 - Optional, but recommended to update
4. **Imports Without Requirements** ⚡ - Won't affect you, but affects others

## Common Commands

```bash
# Generate HTML report (opens in browser)
dep-audit --format html

# Get installation recommendations
dep-audit --show-recommendations

# Check specific project
dep-audit /path/to/project

# Save report to file
dep-audit --output my-audit.html --format html
```

## Example Workflow

1. **Before Deployment**
   ```bash
   # Make sure everything is installed
   dep-audit
   # Fix any missing or conflicting packages
   ```

2. **During Development**
   ```bash
   # Generate HTML report for review
   dep-audit --format html --show-recommendations
   ```

3. **In CI/CD**
   ```bash
   # Fail build if issues found
   dep-audit || exit 1
   ```

## Try the Example

```bash
cd examples/sample_project
dep-audit .
```

This will show you what different issues look like!

## Next Steps

- Read the full [README.md](README.md) for detailed documentation
- Check out [examples/](examples/) for more use cases
- Integrate into your CI/CD pipeline
- Share reports with your team

## Troubleshooting

### "No requirements found"
- Make sure you have `requirements.txt`, `Pipfile`, `pyproject.toml`, or `setup.py`
- Check that you're in the right directory

### "Package not found" errors
- The tool is working correctly! It found packages you need to install
- Run the suggested `pip install` commands

### Slow scanning
- Use `--no-scan-imports` to skip Python file scanning
- This is faster but won't detect imported-but-not-required packages

## Help

```bash
# Show all options
dep-audit --help

# Enable verbose output for debugging
dep-audit -v
```
