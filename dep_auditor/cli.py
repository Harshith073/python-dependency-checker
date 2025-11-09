"""
Command-line interface for Python Dependency Auditor
"""

import argparse
import sys
from pathlib import Path
from .scanner import DependencyScanner
from .analyzer import PackageAnalyzer
from .reporter import ReportGenerator


def main():
    """Main CLI entry point"""
    parser = argparse.ArgumentParser(
        description='Python Dependency Auditor - Scan for missing, outdated, or conflicting packages',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Audit current directory and display text report
  dep-audit

  # Audit specific project directory
  dep-audit /path/to/project

  # Generate HTML report
  dep-audit --format html

  # Save report to specific file
  dep-audit --output my_audit.html --format html

  # Disable import scanning (requirements files only)
  dep-audit --no-scan-imports

  # Check for outdated packages (requires network)
  dep-audit --check-outdated
        """
    )

    parser.add_argument(
        'project_path',
        nargs='?',
        default='.',
        help='Path to project directory (default: current directory)'
    )

    parser.add_argument(
        '-f', '--format',
        choices=['text', 'html', 'both'],
        default='text',
        help='Output format (default: text)'
    )

    parser.add_argument(
        '-o', '--output',
        help='Output file path (auto-generated if not specified)'
    )

    parser.add_argument(
        '--no-scan-imports',
        action='store_true',
        help='Skip scanning Python files for imports'
    )

    parser.add_argument(
        '--check-outdated',
        action='store_true',
        help='Check PyPI for outdated packages (requires network)'
    )

    parser.add_argument(
        '--show-recommendations',
        action='store_true',
        help='Show installation/fix recommendations'
    )

    parser.add_argument(
        '-v', '--verbose',
        action='store_true',
        help='Verbose output'
    )

    parser.add_argument(
        '--version',
        action='version',
        version='%(prog)s 1.0.0'
    )

    args = parser.parse_args()

    # Validate project path
    project_path = Path(args.project_path).resolve()
    if not project_path.exists():
        print(f"Error: Project path does not exist: {project_path}", file=sys.stderr)
        sys.exit(1)

    if not project_path.is_dir():
        print(f"Error: Project path is not a directory: {project_path}", file=sys.stderr)
        sys.exit(1)

    # Run the audit
    try:
        print(f"🔍 Scanning project: {project_path}")
        print()

        # Step 1: Scan dependencies
        if args.verbose:
            print("📋 Scanning requirements files...")

        scanner = DependencyScanner(str(project_path))
        requirements = scanner.scan_requirements()

        if args.verbose:
            print(f"   Found {len(requirements)} requirements")

        imports = set()
        if not args.no_scan_imports:
            if args.verbose:
                print("📁 Scanning Python files for imports...")
            imports = scanner.scan_imports()
            if args.verbose:
                print(f"   Found {len(imports)} unique imports")

        scan_data = {
            'requirements': requirements,
            'imports': imports,
            'project_path': str(project_path)
        }

        # Step 2: Analyze dependencies
        if args.verbose:
            print("🔬 Analyzing dependencies...")

        analyzer = PackageAnalyzer()
        analysis = analyzer.analyze_dependencies(requirements, imports)

        if args.verbose:
            print(f"   Analysis complete")
            print()

        # Step 3: Generate reports
        reporter = ReportGenerator(str(project_path))

        # Text report
        if args.format in ['text', 'both']:
            text_report = reporter.generate_text_report(analysis, scan_data)

            if args.output and args.format == 'text':
                output_path = reporter.save_report(text_report, 'txt', args.output)
                print(f"✅ Text report saved to: {output_path}")
            elif args.format == 'both':
                output_path = reporter.save_report(text_report, 'txt')
                print(f"✅ Text report saved to: {output_path}")
            else:
                # Print to console
                print(text_report)

        # HTML report
        if args.format in ['html', 'both']:
            html_report = reporter.generate_html_report(analysis, scan_data)

            if args.output and args.format == 'html':
                output_path = reporter.save_report(html_report, 'html', args.output)
            else:
                output_path = reporter.save_report(html_report, 'html')

            print(f"✅ HTML report saved to: {output_path}")

        # Show recommendations if requested
        if args.show_recommendations:
            recommendations = analyzer.get_installation_recommendations(analysis)
            if recommendations:
                print()
                print("=" * 80)
                print("INSTALLATION RECOMMENDATIONS")
                print("=" * 80)
                for rec in recommendations:
                    print(rec)

        # Exit with error code if critical issues found
        stats = analysis['statistics']
        if stats['missing_count'] > 0 or stats['conflicts_count'] > 0:
            sys.exit(1)

    except KeyboardInterrupt:
        print("\n\nAudit interrupted by user", file=sys.stderr)
        sys.exit(130)
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        if args.verbose:
            import traceback
            traceback.print_exc()
        sys.exit(1)


if __name__ == '__main__':
    main()
