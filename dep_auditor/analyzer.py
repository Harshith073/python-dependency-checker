"""
Module for analyzing package dependencies and detecting issues
"""

import re
import subprocess
import sys
import json
from typing import Dict, List, Set, Optional, Tuple
from packaging import version
from packaging.specifiers import SpecifierSet, InvalidSpecifier
from packaging.requirements import Requirement, InvalidRequirement
import importlib.metadata
import importlib.util


class PackageAnalyzer:
    """Analyzes installed packages for issues"""

    # Common standard library modules (Python 3.8+)
    STDLIB_MODULES = {
        'abc', 'aifc', 'argparse', 'array', 'ast', 'asyncio', 'atexit',
        'base64', 'bdb', 'binascii', 'binhex', 'bisect', 'builtins',
        'bz2', 'calendar', 'cgi', 'cgitb', 'chunk', 'cmath', 'cmd',
        'code', 'codecs', 'codeop', 'collections', 'colorsys', 'compileall',
        'concurrent', 'configparser', 'contextlib', 'contextvars', 'copy',
        'copyreg', 'cProfile', 'crypt', 'csv', 'ctypes', 'curses',
        'dataclasses', 'datetime', 'dbm', 'decimal', 'difflib', 'dis',
        'distutils', 'doctest', 'email', 'encodings', 'enum', 'errno',
        'faulthandler', 'fcntl', 'filecmp', 'fileinput', 'fnmatch',
        'formatter', 'fractions', 'ftplib', 'functools', 'gc', 'getopt',
        'getpass', 'gettext', 'glob', 'grp', 'gzip', 'hashlib', 'heapq',
        'hmac', 'html', 'http', 'imaplib', 'imghdr', 'imp', 'importlib',
        'inspect', 'io', 'ipaddress', 'itertools', 'json', 'keyword',
        'lib2to3', 'linecache', 'locale', 'logging', 'lzma', 'mailbox',
        'mailcap', 'marshal', 'math', 'mimetypes', 'mmap', 'modulefinder',
        'multiprocessing', 'netrc', 'nis', 'nntplib', 'numbers', 'operator',
        'optparse', 'os', 'ossaudiodev', 'parser', 'pathlib', 'pdb',
        'pickle', 'pickletools', 'pipes', 'pkgutil', 'platform', 'plistlib',
        'poplib', 'posix', 'posixpath', 'pprint', 'profile', 'pstats',
        'pty', 'pwd', 'py_compile', 'pyclbr', 'pydoc', 'queue', 'quopri',
        'random', 're', 'readline', 'reprlib', 'resource', 'rlcompleter',
        'runpy', 'sched', 'secrets', 'select', 'selectors', 'shelve',
        'shlex', 'shutil', 'signal', 'site', 'smtpd', 'smtplib', 'sndhdr',
        'socket', 'socketserver', 'spwd', 'sqlite3', 'ssl', 'stat',
        'statistics', 'string', 'stringprep', 'struct', 'subprocess',
        'sunau', 'symbol', 'symtable', 'sys', 'sysconfig', 'syslog',
        'tabnanny', 'tarfile', 'telnetlib', 'tempfile', 'termios', 'test',
        'textwrap', 'threading', 'time', 'timeit', 'tkinter', 'token',
        'tokenize', 'trace', 'traceback', 'tracemalloc', 'tty', 'turtle',
        'turtledemo', 'types', 'typing', 'unicodedata', 'unittest', 'urllib',
        'uu', 'uuid', 'venv', 'warnings', 'wave', 'weakref', 'webbrowser',
        'winreg', 'winsound', 'wsgiref', 'xdrlib', 'xml', 'xmlrpc', 'zipapp',
        'zipfile', 'zipimport', 'zlib', '_thread'
    }

    # Common module name mappings (import name -> package name)
    MODULE_TO_PACKAGE = {
        'cv2': 'opencv-python',
        'PIL': 'Pillow',
        'yaml': 'PyYAML',
        'sklearn': 'scikit-learn',
        'bs4': 'beautifulsoup4',
        'dateutil': 'python-dateutil',
        'OpenSSL': 'pyOpenSSL',
        'dotenv': 'python-dotenv',
        'jwt': 'PyJWT',
        'magic': 'python-magic',
        'MySQLdb': 'mysqlclient',
        'psycopg2': 'psycopg2-binary',
    }

    def __init__(self):
        self.installed_packages = {}
        self.latest_versions = {}
        self._load_installed_packages()

    def _load_installed_packages(self):
        """Load currently installed packages and their versions"""
        try:
            distributions = importlib.metadata.distributions()
            for dist in distributions:
                name = dist.metadata['Name']
                version_str = dist.metadata['Version']
                self.installed_packages[name.lower()] = {
                    'name': name,
                    'version': version_str
                }
        except Exception as e:
            print(f"Warning: Could not load installed packages: {e}")

    def analyze_dependencies(self, requirements: Dict[str, Optional[str]],
                           imports: Set[str]) -> Dict[str, any]:
        """
        Analyze dependencies for issues
        Returns dict with missing, outdated, conflicts, and recommendations
        """
        results = {
            'missing': [],
            'outdated': [],
            'conflicts': [],
            'unused_installed': [],
            'import_without_requirement': [],
            'statistics': {}
        }

        # Check requirements file packages
        for pkg_name, version_spec in requirements.items():
            pkg_status = self._check_package(pkg_name, version_spec)

            if pkg_status['status'] == 'missing':
                results['missing'].append(pkg_status)
            elif pkg_status['status'] == 'outdated':
                results['outdated'].append(pkg_status)
            elif pkg_status['status'] == 'conflict':
                results['conflicts'].append(pkg_status)

        # Check imported modules
        for module in imports:
            if module in self.STDLIB_MODULES:
                continue

            # Try to map module name to package name
            pkg_name = self.MODULE_TO_PACKAGE.get(module, module)

            # Check if this import is in requirements
            if pkg_name.lower() not in [r.lower() for r in requirements.keys()]:
                # Check if it's installed anyway
                pkg_status = self._check_package(pkg_name, None)
                if pkg_status['status'] != 'missing':
                    results['import_without_requirement'].append({
                        'module': module,
                        'package': pkg_name,
                        'installed_version': pkg_status.get('installed_version')
                    })
                else:
                    # Import found but package not in requirements and not installed
                    results['missing'].append({
                        'package': pkg_name,
                        'module': module,
                        'required_version': None,
                        'installed_version': None,
                        'status': 'missing',
                        'reason': 'Used in imports but not in requirements'
                    })

        # Calculate statistics
        results['statistics'] = {
            'total_requirements': len(requirements),
            'total_imports': len(imports),
            'total_installed': len(self.installed_packages),
            'missing_count': len(results['missing']),
            'outdated_count': len(results['outdated']),
            'conflicts_count': len(results['conflicts']),
            'import_without_requirement_count': len(results['import_without_requirement'])
        }

        return results

    def _check_package(self, pkg_name: str, version_spec: Optional[str]) -> Dict[str, any]:
        """
        Check a single package for issues
        Returns dict with package status information
        """
        result = {
            'package': pkg_name,
            'required_version': version_spec,
            'installed_version': None,
            'latest_version': None,
            'status': 'ok'
        }

        # Check if package is installed
        installed_info = self.installed_packages.get(pkg_name.lower())

        if not installed_info:
            result['status'] = 'missing'
            result['reason'] = 'Package not installed'
            result['recommendation'] = f"pip install {pkg_name}" + (
                f"{version_spec}" if version_spec else ""
            )
            return result

        installed_ver = installed_info['version']
        result['installed_version'] = installed_ver

        # Check version conflicts
        if version_spec:
            try:
                # Parse version specifier
                if version_spec.startswith(('==', '>=', '<=', '>', '<', '~=', '!=')):
                    spec = SpecifierSet(version_spec)
                else:
                    # Assume == if no operator
                    spec = SpecifierSet(f"=={version_spec}")

                if installed_ver not in spec:
                    result['status'] = 'conflict'
                    result['reason'] = f"Installed version {installed_ver} does not match requirement {version_spec}"
                    result['recommendation'] = f"pip install {pkg_name}{version_spec}"
                    return result

            except (InvalidSpecifier, InvalidRequirement) as e:
                result['status'] = 'error'
                result['reason'] = f"Invalid version specifier: {version_spec}"
                return result

        # Check if package is outdated (if we can get latest version)
        latest_ver = self._get_latest_version(pkg_name)
        if latest_ver:
            result['latest_version'] = latest_ver
            try:
                if version.parse(installed_ver) < version.parse(latest_ver):
                    result['status'] = 'outdated'
                    result['reason'] = f"Newer version available: {latest_ver}"
                    result['recommendation'] = f"pip install --upgrade {pkg_name}"
            except Exception:
                pass

        return result

    def _get_latest_version(self, pkg_name: str) -> Optional[str]:
        """
        Get latest version of a package from PyPI
        Uses offline cache if available, otherwise tries PyPI
        """
        if pkg_name in self.latest_versions:
            return self.latest_versions[pkg_name]

        try:
            # Try using pip to get package info
            result = subprocess.run(
                [sys.executable, '-m', 'pip', 'index', 'versions', pkg_name],
                capture_output=True,
                text=True,
                timeout=5
            )

            if result.returncode == 0:
                # Parse output to find latest version
                output = result.stdout
                # Look for "Available versions: x.x.x, ..."
                for line in output.split('\n'):
                    if 'Available versions:' in line or pkg_name in line:
                        # Extract version numbers
                        versions = re.findall(r'\d+\.\d+\.\d+(?:\.\d+)?(?:[a-z]\d+)?', line)
                        if versions:
                            latest = versions[0]
                            self.latest_versions[pkg_name] = latest
                            return latest

        except (subprocess.TimeoutExpired, FileNotFoundError):
            pass

        # Fallback: return None (can't determine latest version offline)
        return None

    def get_installation_recommendations(self, analysis_results: Dict[str, any]) -> List[str]:
        """Generate installation/fix recommendations"""
        recommendations = []

        # Missing packages
        if analysis_results['missing']:
            recommendations.append("## Missing Packages")
            for pkg in analysis_results['missing']:
                recommendations.append(f"pip install {pkg['package']}" + (
                    pkg['required_version'] if pkg.get('required_version') else ""
                ))
            recommendations.append("")

        # Conflicting versions
        if analysis_results['conflicts']:
            recommendations.append("## Version Conflicts")
            for pkg in analysis_results['conflicts']:
                recommendations.append(
                    f"pip install {pkg['package']}{pkg['required_version']} "
                    f"# Currently: {pkg['installed_version']}"
                )
            recommendations.append("")

        # Outdated packages
        if analysis_results['outdated']:
            recommendations.append("## Outdated Packages (Updates Available)")
            for pkg in analysis_results['outdated']:
                recommendations.append(
                    f"pip install --upgrade {pkg['package']} "
                    f"# {pkg['installed_version']} -> {pkg.get('latest_version', 'latest')}"
                )
            recommendations.append("")

        # Imports without requirements
        if analysis_results['import_without_requirement']:
            recommendations.append("## Imported but Not in Requirements")
            recommendations.append("# Consider adding these to requirements.txt:")
            for item in analysis_results['import_without_requirement']:
                recommendations.append(f"# {item['package']}")
            recommendations.append("")

        return recommendations
