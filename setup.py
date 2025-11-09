"""
Setup configuration for Python Dependency Auditor
"""

from setuptools import setup, find_packages
from pathlib import Path

# Read README for long description
readme_file = Path(__file__).parent / 'README.md'
long_description = readme_file.read_text(encoding='utf-8') if readme_file.exists() else ''

setup(
    name='python-dependency-auditor',
    version='1.0.0',
    description='A local Python environment auditing tool for scanning dependency issues',
    long_description=long_description,
    long_description_content_type='text/markdown',
    author='Python Dependency Checker',
    python_requires='>=3.8',
    packages=find_packages(),
    install_requires=[
        'packaging>=20.0',
    ],
    extras_require={
        'toml': ['tomli>=1.0.0;python_version<"3.11"'],
        'dev': [
            'pytest>=6.0',
            'pytest-cov>=2.0',
        ],
    },
    entry_points={
        'console_scripts': [
            'dep-audit=dep_auditor.cli:main',
        ],
    },
    classifiers=[
        'Development Status :: 4 - Beta',
        'Intended Audience :: Developers',
        'License :: OSI Approved :: MIT License',
        'Programming Language :: Python :: 3',
        'Programming Language :: Python :: 3.8',
        'Programming Language :: Python :: 3.9',
        'Programming Language :: Python :: 3.10',
        'Programming Language :: Python :: 3.11',
        'Programming Language :: Python :: 3.12',
        'Topic :: Software Development :: Quality Assurance',
        'Topic :: System :: Systems Administration',
    ],
    keywords='dependencies packages audit environment requirements pip',
)
