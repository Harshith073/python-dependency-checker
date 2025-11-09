# Python Dependency Auditor

A local Python environment auditing tool that scans for missing, outdated, or conflicting packages. Built entirely with Python's packaging libraries, it helps maintain reproducible environments for developers working offline.

## Features

- **Multiple Requirements Format Support**: Reads `requirements.txt`, `Pipfile`, `pyproject.toml`, and `setup.py`
- **Import Analysis**: Scans Python files to detect imported packages
- **Comprehensive Checks**:
  - Missing packages
  - Version conflicts
  - Outdated packages
  - Packages imported but not in requirements
- **Multiple Report Formats**: Generate HTML or text-based reports
- **Offline-First**: Works without internet connection (online features are optional)
- **No Cloud Dependencies**: Completely local tool, no reliance on PyUp or GitHub Actions

## Installation

### From Source

```bash
git clone https://github.com/yourusername/python-dependency-checker.git
cd python-dependency-checker
pip install -e .
```

### Requirements

- Python 3.8+
- `packaging` library (automatically installed)
- Optional: `tomli` for TOML support on Python < 3.11

## Usage

### Basic Usage

```bash
# Audit current directory
dep-audit

# Audit specific project
dep-audit /path/to/project

# Generate HTML report
dep-audit --format html

# Generate both text and HTML reports
dep-audit --format both
```

### Advanced Options

```bash
# Save report to specific file
dep-audit --output audit_report.html --format html

# Skip import scanning (faster, requirements files only)
dep-audit --no-scan-imports

# Show installation recommendations
dep-audit --show-recommendations

# Verbose output
dep-audit -v

# Get help
dep-audit --help
```

### Programmatic Usage

```python
from dep_auditor import DependencyScanner, PackageAnalyzer, ReportGenerator

# Scan project
scanner = DependencyScanner('/path/to/project')
requirements = scanner.scan_requirements()
imports = scanner.scan_imports()

# Analyze dependencies
analyzer = PackageAnalyzer()
analysis = analyzer.analyze_dependencies(requirements, imports)

# Generate report
reporter = ReportGenerator('/path/to/project')
html_report = reporter.generate_html_report(analysis, {
    'requirements': requirements,
    'imports': imports,
    'project_path': '/path/to/project'
})

# Save report
reporter.save_report(html_report, 'html', 'audit.html')
```

## Report Types

### Text Report

A plain text report suitable for terminal output or logging:

```
================================================================================
PYTHON DEPENDENCY AUDIT REPORT
================================================================================
Project: /home/user/my-project
Generated: 2024-11-09 10:30:45
================================================================================

SUMMARY STATISTICS
--------------------------------------------------------------------------------
Total Requirements: 25
Total Imports Found: 18
Total Installed Packages: 150
Missing Packages: 2
Outdated Packages: 5
Version Conflicts: 1
...
```

### HTML Report

A modern, styled HTML report with:
- Visual health status indicator
- Statistics dashboard
- Color-coded issue sections
- Installation recommendations
- Responsive design

## What It Checks

### 1. Missing Packages

Detects packages that are:
- Listed in requirements but not installed
- Imported in code but not installed

### 2. Version Conflicts

Identifies when:
- Installed version doesn't match requirements specification
- Multiple conflicting version constraints exist

### 3. Outdated Packages

Finds packages with newer versions available (requires network connection)

### 4. Imports Without Requirements

Discovers packages that are:
- Used in your code (imported)
- Not listed in requirements files
- Important for reproducibility

## Supported Requirements Formats

### requirements.txt

```
django==4.2.0
requests>=2.28.0
numpy<2.0.0
```

### Pipfile

```toml
[packages]
django = "==4.2.0"
requests = ">=2.28.0"
```

### pyproject.toml (Poetry)

```toml
[tool.poetry.dependencies]
python = "^3.8"
django = "^4.2.0"
requests = "^2.28.0"
```

### pyproject.toml (PEP 621)

```toml
[project]
dependencies = [
    "django>=4.2.0",
    "requests>=2.28.0",
]
```

### setup.py

```python
setup(
    name="my-package",
    install_requires=[
        "django>=4.2.0",
        "requests>=2.28.0",
    ],
)
```

## Use Cases

### 1. Offline Development

Teams working in air-gapped environments can audit their dependencies without internet access.

### 2. Pre-Deployment Checks

Verify all dependencies are properly installed before deploying to production.

### 3. CI/CD Integration

```bash
# Fail build if missing packages or conflicts found
dep-audit --format text || exit 1
```

### 4. Code Review

Generate HTML reports to review dependency changes:

```bash
dep-audit --format html --output review.html
```

### 5. Dependency Cleanup

Find and remove unused packages:

```bash
dep-audit --show-recommendations
```

## Architecture

```
dep_auditor/
├── __init__.py          # Package initialization
├── scanner.py           # Scans requirements files and imports
├── analyzer.py          # Analyzes packages for issues
├── reporter.py          # Generates reports
└── cli.py              # Command-line interface
```

### Core Components

1. **DependencyScanner**: Reads various requirements formats and scans Python files
2. **PackageAnalyzer**: Checks installed packages against requirements
3. **ReportGenerator**: Creates formatted reports

## Comparison with Other Tools

| Feature | dep-audit | pip-audit | safety | PyUp |
|---------|-----------|-----------|---------|------|
| Offline operation | ✅ | Limited | ❌ | ❌ |
| Import scanning | ✅ | ❌ | ❌ | ❌ |
| HTML reports | ✅ | ❌ | ❌ | ✅ |
| Multiple formats | ✅ | ❌ | ❌ | Limited |
| Self-hosted | ✅ | ✅ | ✅ | ❌ |
| Security scanning | ❌ | ✅ | ✅ | ✅ |

## Limitations

- **Security vulnerabilities**: This tool does NOT scan for security issues (use `pip-audit` or `safety` for that)
- **Latest version checking**: Requires network connection to check PyPI for latest versions
- **Complex dependencies**: May not resolve all transitive dependency conflicts

## Contributing

Contributions are welcome! Areas for improvement:

- Support for more requirements formats (conda, poetry.lock)
- Better conflict resolution suggestions
- Integration with virtual environment managers
- Caching layer for offline latest-version checks

## License

MIT License - see LICENSE file for details

## Acknowledgments

Built with Python's excellent packaging ecosystem:
- `packaging` - Version parsing and comparison
- `importlib.metadata` - Package discovery
- Standard library - File parsing and AST analysis

## FAQ

### Q: Why not use pip-audit or safety?

A: Those tools focus on security vulnerabilities. This tool focuses on dependency completeness and version management, with offline-first design.

### Q: Can I use this in CI/CD?

A: Yes! The tool exits with code 1 if critical issues are found, making it suitable for CI/CD pipelines.

### Q: Does it modify my environment?

A: No, this is a read-only audit tool. It only reports issues and suggests fixes.

### Q: How does it handle private packages?

A: It checks if they're installed but can't verify latest versions without access to your private index.

## Examples

See the `examples/` directory for sample projects and outputs.
