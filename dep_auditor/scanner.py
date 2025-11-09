"""
Module for scanning project dependencies from various sources
"""

import os
import re
import ast
import sys
from pathlib import Path
from typing import Dict, List, Set, Optional, Tuple
import configparser


class DependencyScanner:
    """Scans project for dependencies from requirements files and Python imports"""

    def __init__(self, project_path: str = "."):
        self.project_path = Path(project_path).resolve()
        self.requirements = {}
        self.imports = set()

    def scan_all(self) -> Dict[str, any]:
        """Scan all dependency sources in the project"""
        return {
            'requirements': self.scan_requirements(),
            'imports': self.scan_imports(),
            'project_path': str(self.project_path)
        }

    def scan_requirements(self) -> Dict[str, Optional[str]]:
        """
        Scan various requirements file formats
        Returns dict of package_name: version_spec
        """
        requirements = {}

        # Try different requirement file formats
        req_files = [
            'requirements.txt',
            'requirements/base.txt',
            'requirements/production.txt',
            'requirements/dev.txt',
            'requirements-dev.txt',
            'requirements-prod.txt',
        ]

        for req_file in req_files:
            req_path = self.project_path / req_file
            if req_path.exists():
                requirements.update(self._parse_requirements_txt(req_path))

        # Try Pipfile
        pipfile_path = self.project_path / 'Pipfile'
        if pipfile_path.exists():
            requirements.update(self._parse_pipfile(pipfile_path))

        # Try pyproject.toml
        pyproject_path = self.project_path / 'pyproject.toml'
        if pyproject_path.exists():
            requirements.update(self._parse_pyproject_toml(pyproject_path))

        # Try setup.py
        setup_path = self.project_path / 'setup.py'
        if setup_path.exists():
            requirements.update(self._parse_setup_py(setup_path))

        self.requirements = requirements
        return requirements

    def _parse_requirements_txt(self, file_path: Path) -> Dict[str, Optional[str]]:
        """Parse requirements.txt format"""
        requirements = {}

        with open(file_path, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()

                # Skip comments and empty lines
                if not line or line.startswith('#'):
                    continue

                # Skip -r includes and other flags
                if line.startswith('-'):
                    continue

                # Remove inline comments
                if '#' in line:
                    line = line.split('#')[0].strip()

                # Parse package specification
                pkg_name, version = self._parse_package_spec(line)
                if pkg_name:
                    requirements[pkg_name] = version

        return requirements

    def _parse_package_spec(self, spec: str) -> Tuple[Optional[str], Optional[str]]:
        """Parse a package specification like 'package==1.0.0' or 'package>=1.0'"""
        # Handle extras like package[extra]==1.0.0
        spec = re.sub(r'\[.*?\]', '', spec)

        # Common version operators
        operators = ['==', '>=', '<=', '>', '<', '~=', '!=']

        for op in operators:
            if op in spec:
                parts = spec.split(op, 1)
                pkg_name = parts[0].strip()
                version = op + parts[1].strip() if len(parts) > 1 else None
                return pkg_name, version

        # No version specified
        pkg_name = spec.strip()
        if pkg_name and not pkg_name.startswith('http'):
            return pkg_name, None

        return None, None

    def _parse_pipfile(self, file_path: Path) -> Dict[str, Optional[str]]:
        """Parse Pipfile format (basic TOML parsing)"""
        requirements = {}

        try:
            import tomli
        except ImportError:
            try:
                import tomllib as tomli
            except ImportError:
                # Basic regex-based parsing if toml library not available
                return self._parse_pipfile_regex(file_path)

        try:
            with open(file_path, 'rb') as f:
                data = tomli.load(f)

            for section in ['packages', 'dev-packages']:
                if section in data:
                    for pkg, version in data[section].items():
                        if isinstance(version, str):
                            requirements[pkg] = version if version != '*' else None
                        elif isinstance(version, dict):
                            if 'version' in version:
                                requirements[pkg] = version['version']
        except Exception as e:
            print(f"Warning: Could not parse Pipfile: {e}")

        return requirements

    def _parse_pipfile_regex(self, file_path: Path) -> Dict[str, Optional[str]]:
        """Fallback regex-based Pipfile parser"""
        requirements = {}

        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()

        # Simple regex to extract package = "version" patterns
        pattern = r'(\w+(?:-\w+)*)\s*=\s*["\']([^"\']+)["\']'
        matches = re.findall(pattern, content)

        for pkg, version in matches:
            if version != '*':
                requirements[pkg] = version
            else:
                requirements[pkg] = None

        return requirements

    def _parse_pyproject_toml(self, file_path: Path) -> Dict[str, Optional[str]]:
        """Parse pyproject.toml format"""
        requirements = {}

        try:
            import tomli
        except ImportError:
            try:
                import tomllib as tomli
            except ImportError:
                return {}

        try:
            with open(file_path, 'rb') as f:
                data = tomli.load(f)

            # Poetry format
            if 'tool' in data and 'poetry' in data['tool']:
                if 'dependencies' in data['tool']['poetry']:
                    for pkg, version in data['tool']['poetry']['dependencies'].items():
                        if pkg == 'python':
                            continue
                        if isinstance(version, str):
                            requirements[pkg] = version
                        elif isinstance(version, dict) and 'version' in version:
                            requirements[pkg] = version['version']

            # PEP 621 format
            if 'project' in data and 'dependencies' in data['project']:
                for dep in data['project']['dependencies']:
                    pkg_name, version = self._parse_package_spec(dep)
                    if pkg_name:
                        requirements[pkg_name] = version

        except Exception as e:
            print(f"Warning: Could not parse pyproject.toml: {e}")

        return requirements

    def _parse_setup_py(self, file_path: Path) -> Dict[str, Optional[str]]:
        """Parse setup.py for install_requires"""
        requirements = {}

        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()

            # Parse AST to find install_requires
            tree = ast.parse(content)

            for node in ast.walk(tree):
                if isinstance(node, ast.Call):
                    if hasattr(node.func, 'id') and node.func.id == 'setup':
                        for keyword in node.keywords:
                            if keyword.arg == 'install_requires':
                                if isinstance(keyword.value, ast.List):
                                    for elt in keyword.value.elts:
                                        if isinstance(elt, ast.Constant):
                                            pkg_name, version = self._parse_package_spec(elt.value)
                                            if pkg_name:
                                                requirements[pkg_name] = version
        except Exception as e:
            print(f"Warning: Could not parse setup.py: {e}")

        return requirements

    def scan_imports(self, exclude_dirs: Optional[List[str]] = None) -> Set[str]:
        """
        Scan Python files in the project for import statements
        Returns set of imported module names
        """
        if exclude_dirs is None:
            exclude_dirs = ['.git', '.svn', '__pycache__', 'venv', 'env',
                          '.venv', '.env', 'node_modules', '.tox', 'build', 'dist']

        imports = set()

        for py_file in self._find_python_files(exclude_dirs):
            imports.update(self._extract_imports(py_file))

        self.imports = imports
        return imports

    def _find_python_files(self, exclude_dirs: List[str]) -> List[Path]:
        """Find all Python files in the project"""
        python_files = []

        for root, dirs, files in os.walk(self.project_path):
            # Remove excluded directories from search
            dirs[:] = [d for d in dirs if d not in exclude_dirs]

            for file in files:
                if file.endswith('.py'):
                    python_files.append(Path(root) / file)

        return python_files

    def _extract_imports(self, file_path: Path) -> Set[str]:
        """Extract import statements from a Python file"""
        imports = set()

        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()

            tree = ast.parse(content)

            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    for alias in node.names:
                        # Get top-level module name
                        module = alias.name.split('.')[0]
                        imports.add(module)
                elif isinstance(node, ast.ImportFrom):
                    if node.module:
                        # Get top-level module name
                        module = node.module.split('.')[0]
                        imports.add(module)

        except Exception as e:
            # Silently skip files that can't be parsed
            pass

        return imports

    def get_unique_dependencies(self) -> Set[str]:
        """Get unique package names from all sources"""
        deps = set(self.requirements.keys())
        deps.update(self.imports)
        return deps
