"""
Module for generating dependency audit reports in various formats
"""

from datetime import datetime
from typing import Dict, List
from pathlib import Path


class ReportGenerator:
    """Generates dependency audit reports in HTML and text formats"""

    def __init__(self, project_path: str = "."):
        self.project_path = project_path
        self.timestamp = datetime.now()

    def generate_text_report(self, analysis: Dict[str, any],
                            scan_data: Dict[str, any]) -> str:
        """Generate a plain text report"""
        lines = []
        lines.append("=" * 80)
        lines.append("PYTHON DEPENDENCY AUDIT REPORT")
        lines.append("=" * 80)
        lines.append(f"Project: {scan_data['project_path']}")
        lines.append(f"Generated: {self.timestamp.strftime('%Y-%m-%d %H:%M:%S')}")
        lines.append("=" * 80)
        lines.append("")

        # Statistics
        stats = analysis['statistics']
        lines.append("SUMMARY STATISTICS")
        lines.append("-" * 80)
        lines.append(f"Total Requirements: {stats['total_requirements']}")
        lines.append(f"Total Imports Found: {stats['total_imports']}")
        lines.append(f"Total Installed Packages: {stats['total_installed']}")
        lines.append(f"Missing Packages: {stats['missing_count']}")
        lines.append(f"Outdated Packages: {stats['outdated_count']}")
        lines.append(f"Version Conflicts: {stats['conflicts_count']}")
        lines.append(f"Imports Without Requirements: {stats['import_without_requirement_count']}")
        lines.append("")

        # Missing packages
        if analysis['missing']:
            lines.append("MISSING PACKAGES")
            lines.append("-" * 80)
            for pkg in analysis['missing']:
                lines.append(f"  Package: {pkg['package']}")
                if pkg.get('required_version'):
                    lines.append(f"  Required: {pkg['required_version']}")
                lines.append(f"  Reason: {pkg.get('reason', 'Not installed')}")
                if pkg.get('recommendation'):
                    lines.append(f"  Fix: {pkg['recommendation']}")
                lines.append("")
        else:
            lines.append("MISSING PACKAGES: None")
            lines.append("")

        # Version conflicts
        if analysis['conflicts']:
            lines.append("VERSION CONFLICTS")
            lines.append("-" * 80)
            for pkg in analysis['conflicts']:
                lines.append(f"  Package: {pkg['package']}")
                lines.append(f"  Required: {pkg['required_version']}")
                lines.append(f"  Installed: {pkg['installed_version']}")
                lines.append(f"  Reason: {pkg.get('reason', 'Version mismatch')}")
                if pkg.get('recommendation'):
                    lines.append(f"  Fix: {pkg['recommendation']}")
                lines.append("")
        else:
            lines.append("VERSION CONFLICTS: None")
            lines.append("")

        # Outdated packages
        if analysis['outdated']:
            lines.append("OUTDATED PACKAGES")
            lines.append("-" * 80)
            for pkg in analysis['outdated']:
                lines.append(f"  Package: {pkg['package']}")
                lines.append(f"  Installed: {pkg['installed_version']}")
                lines.append(f"  Latest: {pkg.get('latest_version', 'Unknown')}")
                if pkg.get('recommendation'):
                    lines.append(f"  Update: {pkg['recommendation']}")
                lines.append("")
        else:
            lines.append("OUTDATED PACKAGES: None")
            lines.append("")

        # Imports without requirements
        if analysis['import_without_requirement']:
            lines.append("IMPORTS WITHOUT REQUIREMENTS")
            lines.append("-" * 80)
            lines.append("These modules are imported but not listed in requirements:")
            for item in analysis['import_without_requirement']:
                lines.append(f"  Module: {item['module']} (Package: {item['package']})")
                if item.get('installed_version'):
                    lines.append(f"  Installed Version: {item['installed_version']}")
                lines.append("")
        else:
            lines.append("IMPORTS WITHOUT REQUIREMENTS: None")
            lines.append("")

        # Recommendations
        lines.append("RECOMMENDATIONS")
        lines.append("-" * 80)
        if stats['missing_count'] > 0 or stats['conflicts_count'] > 0:
            lines.append("CRITICAL: Fix missing packages and version conflicts first!")
            lines.append("")

        if stats['import_without_requirement_count'] > 0:
            lines.append("WARNING: Add imported packages to requirements.txt for reproducibility")
            lines.append("")

        if stats['outdated_count'] > 0:
            lines.append("INFO: Consider updating outdated packages for security and features")
            lines.append("")

        if stats['missing_count'] == 0 and stats['conflicts_count'] == 0:
            lines.append("Your environment looks good! All required packages are properly installed.")
            lines.append("")

        lines.append("=" * 80)
        lines.append("END OF REPORT")
        lines.append("=" * 80)

        return "\n".join(lines)

    def generate_html_report(self, analysis: Dict[str, any],
                            scan_data: Dict[str, any]) -> str:
        """Generate an HTML report with styling"""
        stats = analysis['statistics']

        # Determine overall health status
        if stats['missing_count'] > 0 or stats['conflicts_count'] > 0:
            health_status = "critical"
            health_text = "Critical Issues Found"
            health_color = "#dc3545"
        elif stats['import_without_requirement_count'] > 0:
            health_status = "warning"
            health_text = "Warnings Present"
            health_color = "#ffc107"
        elif stats['outdated_count'] > 0:
            health_status = "info"
            health_text = "Updates Available"
            health_color = "#17a2b8"
        else:
            health_status = "success"
            health_text = "Healthy"
            health_color = "#28a745"

        html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Python Dependency Audit Report</title>
    <style>
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}

        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, Cantarell, sans-serif;
            line-height: 1.6;
            color: #333;
            background-color: #f5f5f5;
            padding: 20px;
        }}

        .container {{
            max-width: 1200px;
            margin: 0 auto;
            background: white;
            border-radius: 8px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
            overflow: hidden;
        }}

        .header {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 40px;
            text-align: center;
        }}

        .header h1 {{
            font-size: 2.5em;
            margin-bottom: 10px;
        }}

        .header .meta {{
            font-size: 0.9em;
            opacity: 0.9;
        }}

        .health-badge {{
            display: inline-block;
            padding: 10px 20px;
            border-radius: 20px;
            font-weight: bold;
            margin-top: 15px;
            background-color: {health_color};
        }}

        .stats-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 20px;
            padding: 40px;
            background-color: #f8f9fa;
        }}

        .stat-card {{
            background: white;
            padding: 20px;
            border-radius: 8px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.05);
            text-align: center;
        }}

        .stat-card .number {{
            font-size: 2.5em;
            font-weight: bold;
            color: #667eea;
        }}

        .stat-card .label {{
            color: #666;
            font-size: 0.9em;
            margin-top: 5px;
        }}

        .stat-card.alert .number {{
            color: #dc3545;
        }}

        .stat-card.warning .number {{
            color: #ffc107;
        }}

        .stat-card.info .number {{
            color: #17a2b8;
        }}

        .section {{
            padding: 40px;
            border-bottom: 1px solid #e0e0e0;
        }}

        .section:last-child {{
            border-bottom: none;
        }}

        .section h2 {{
            color: #333;
            margin-bottom: 20px;
            padding-bottom: 10px;
            border-bottom: 2px solid #667eea;
        }}

        .package-list {{
            list-style: none;
        }}

        .package-item {{
            background: #f8f9fa;
            padding: 15px;
            margin-bottom: 15px;
            border-radius: 6px;
            border-left: 4px solid #667eea;
        }}

        .package-item.critical {{
            border-left-color: #dc3545;
            background: #fff5f5;
        }}

        .package-item.warning {{
            border-left-color: #ffc107;
            background: #fffbf0;
        }}

        .package-item.info {{
            border-left-color: #17a2b8;
            background: #f0f9ff;
        }}

        .package-name {{
            font-size: 1.2em;
            font-weight: bold;
            color: #333;
            margin-bottom: 8px;
        }}

        .package-detail {{
            margin: 5px 0;
            color: #666;
        }}

        .package-detail strong {{
            color: #333;
        }}

        .recommendation {{
            background: #e7f3ff;
            padding: 8px 12px;
            border-radius: 4px;
            margin-top: 8px;
            font-family: 'Courier New', monospace;
            font-size: 0.9em;
        }}

        .no-issues {{
            text-align: center;
            padding: 30px;
            color: #28a745;
            font-size: 1.1em;
        }}

        .footer {{
            text-align: center;
            padding: 20px;
            background-color: #f8f9fa;
            color: #666;
            font-size: 0.9em;
        }}

        code {{
            background: #f4f4f4;
            padding: 2px 6px;
            border-radius: 3px;
            font-family: 'Courier New', monospace;
        }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🔍 Python Dependency Audit</h1>
            <div class="meta">
                <div>Project: {scan_data['project_path']}</div>
                <div>Generated: {self.timestamp.strftime('%Y-%m-%d %H:%M:%S')}</div>
            </div>
            <div class="health-badge">{health_text}</div>
        </div>

        <div class="stats-grid">
            <div class="stat-card">
                <div class="number">{stats['total_requirements']}</div>
                <div class="label">Requirements</div>
            </div>
            <div class="stat-card">
                <div class="number">{stats['total_imports']}</div>
                <div class="label">Imports Found</div>
            </div>
            <div class="stat-card">
                <div class="number">{stats['total_installed']}</div>
                <div class="label">Installed Packages</div>
            </div>
            <div class="stat-card alert">
                <div class="number">{stats['missing_count']}</div>
                <div class="label">Missing</div>
            </div>
            <div class="stat-card alert">
                <div class="number">{stats['conflicts_count']}</div>
                <div class="label">Conflicts</div>
            </div>
            <div class="stat-card info">
                <div class="number">{stats['outdated_count']}</div>
                <div class="label">Outdated</div>
            </div>
            <div class="stat-card warning">
                <div class="number">{stats['import_without_requirement_count']}</div>
                <div class="label">Not in Requirements</div>
            </div>
        </div>
"""

        # Missing packages section
        if analysis['missing']:
            html += """
        <div class="section">
            <h2>❌ Missing Packages</h2>
            <ul class="package-list">
"""
            for pkg in analysis['missing']:
                html += f"""
                <li class="package-item critical">
                    <div class="package-name">{pkg['package']}</div>
"""
                if pkg.get('required_version'):
                    html += f"""                    <div class="package-detail"><strong>Required:</strong> {pkg['required_version']}</div>\n"""
                html += f"""                    <div class="package-detail"><strong>Status:</strong> {pkg.get('reason', 'Not installed')}</div>\n"""
                if pkg.get('recommendation'):
                    html += f"""                    <div class="recommendation">💡 {pkg['recommendation']}</div>\n"""
                html += """                </li>\n"""
            html += """            </ul>
        </div>
"""

        # Conflicts section
        if analysis['conflicts']:
            html += """
        <div class="section">
            <h2>⚠️ Version Conflicts</h2>
            <ul class="package-list">
"""
            for pkg in analysis['conflicts']:
                html += f"""
                <li class="package-item critical">
                    <div class="package-name">{pkg['package']}</div>
                    <div class="package-detail"><strong>Required:</strong> {pkg['required_version']}</div>
                    <div class="package-detail"><strong>Installed:</strong> {pkg['installed_version']}</div>
                    <div class="package-detail"><strong>Issue:</strong> {pkg.get('reason', 'Version mismatch')}</div>
"""
                if pkg.get('recommendation'):
                    html += f"""                    <div class="recommendation">💡 {pkg['recommendation']}</div>\n"""
                html += """                </li>\n"""
            html += """            </ul>
        </div>
"""

        # Outdated packages section
        if analysis['outdated']:
            html += """
        <div class="section">
            <h2>📦 Outdated Packages</h2>
            <ul class="package-list">
"""
            for pkg in analysis['outdated']:
                html += f"""
                <li class="package-item info">
                    <div class="package-name">{pkg['package']}</div>
                    <div class="package-detail"><strong>Installed:</strong> {pkg['installed_version']}</div>
                    <div class="package-detail"><strong>Latest:</strong> {pkg.get('latest_version', 'Unknown')}</div>
"""
                if pkg.get('recommendation'):
                    html += f"""                    <div class="recommendation">💡 {pkg['recommendation']}</div>\n"""
                html += """                </li>\n"""
            html += """            </ul>
        </div>
"""

        # Imports without requirements section
        if analysis['import_without_requirement']:
            html += """
        <div class="section">
            <h2>⚡ Imports Without Requirements</h2>
            <p style="margin-bottom: 15px; color: #666;">These modules are imported in your code but not listed in requirements files:</p>
            <ul class="package-list">
"""
            for item in analysis['import_without_requirement']:
                html += f"""
                <li class="package-item warning">
                    <div class="package-name">{item['module']}</div>
                    <div class="package-detail"><strong>Package:</strong> {item['package']}</div>
"""
                if item.get('installed_version'):
                    html += f"""                    <div class="package-detail"><strong>Installed:</strong> {item['installed_version']}</div>\n"""
                html += f"""                    <div class="recommendation">💡 Consider adding to requirements.txt</div>
                </li>
"""
            html += """            </ul>
        </div>
"""

        # All clear section
        if not any([analysis['missing'], analysis['conflicts'],
                   analysis['outdated'], analysis['import_without_requirement']]):
            html += """
        <div class="section">
            <div class="no-issues">
                ✅ Excellent! Your environment is in great shape.<br>
                All dependencies are properly installed and up to date.
            </div>
        </div>
"""

        html += f"""
        <div class="footer">
            Generated by Python Dependency Auditor | {self.timestamp.strftime('%Y-%m-%d %H:%M:%S')}
        </div>
    </div>
</body>
</html>
"""

        return html

    def save_report(self, content: str, format: str = 'txt',
                   output_path: str = None) -> str:
        """Save report to file"""
        if output_path is None:
            timestamp_str = self.timestamp.strftime('%Y%m%d_%H%M%S')
            output_path = f"dependency_audit_{timestamp_str}.{format}"

        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(content)

        return output_path
