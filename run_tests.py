#!/usr/bin/env python3
"""
Test Runner for Playwright Automation Framework

This script provides a convenient way to run tests with various options.
"""

import argparse
import subprocess
import sys
from pathlib import Path

from config import config


def check_dependencies():
    """Check if required dependencies are installed."""
    try:
        import playwright
        import pytest
        print("✓ Dependencies are installed")
        return True
    except ImportError as e:
        print(f"✗ Missing dependency: {e}")
        print("Please install dependencies with: pip install -r requirements.txt")
        return False


def check_playwright_browsers():
    """Check if Playwright browsers are installed."""
    try:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as p:
            browsers = []
            for browser_type in [p.chromium, p.firefox, p.webkit]:
                try:
                    browser_type.launch(headless=True, timeout=5000)
                    browsers.append(browser_type.name)
                    browser_type.launch().close()
                except:
                    pass
            
            if browsers:
                print(f"✓ Playwright browsers available: {', '.join(browsers)}")
                return True
            else:
                print("✗ No Playwright browsers installed")
                print("Install with: playwright install chromium")
                return False
    except Exception as e:
        print(f"✗ Error checking browsers: {e}")
        return False


def run_pytest(args):
    """Run pytest with the given arguments."""
    cmd = [sys.executable, "-m", "pytest"] + args
    print(f"Running: {' '.join(cmd)}")
    
    try:
        result = subprocess.run(cmd, check=False)
        return result.returncode
    except KeyboardInterrupt:
        print("\nTest run interrupted by user")
        return 130
    except Exception as e:
        print(f"Error running tests: {e}")
        return 1


def convert_recordings():
    """Convert recordings to tests."""
    try:
        from utils.recorder_converter import RecorderConverter
        
        recordings_dir = Path("recordings")
        tests_dir = Path("tests")
        
        if not recordings_dir.exists():
            print("No recordings directory found")
            return
        
        converter = RecorderConverter()
        converted = converter.batch_convert(recordings_dir, tests_dir)
        
        if converted:
            print(f"Converted {len(converted)} recording(s) to test(s)")
        else:
            print("No recordings found to convert")
    except Exception as e:
        print(f"Error converting recordings: {e}")


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(description="Playwright Automation Test Runner")
    parser.add_argument("--check", action="store_true", help="Check dependencies only")
    parser.add_argument("--convert", action="store_true", help="Convert recordings to tests")
    parser.add_argument("--browser", default=config.browser, help="Browser to use")
    parser.add_argument("--headless", action="store_true", default=config.headless,
                       help="Run in headless mode")
    parser.add_argument("--base-url", default=config.base_url, help="Base URL for tests")
    parser.add_argument("--html", action="store_true", help="Generate HTML report")
    parser.add_argument("--parallel", action="store_true", help="Run tests in parallel")
    parser.add_argument("--smoke", action="store_true", help="Run only smoke tests")
    parser.add_argument("--recorded", action="store_true", help="Run only recorded tests")
    parser.add_argument("--test", help="Run specific test file or test name")
    parser.add_argument("pytest_args", nargs="*", help="Additional arguments for pytest")
    
    args = parser.parse_args()
    
    # Check dependencies if requested
    if args.check:
        check_dependencies()
        check_playwright_browsers()
        return 0
    
    # Convert recordings if requested
    if args.convert:
        convert_recordings()
        return 0
    
    # Build pytest arguments
    pytest_args = []
    
    # Add browser configuration
    if args.browser != config.browser:
        pytest_args.extend(["--browser", args.browser])
    
    if args.headless != config.headless:
        pytest_args.extend(["--headless", str(args.headless).lower()])
    
    if args.base_url != config.base_url:
        pytest_args.extend(["--base-url", args.base_url])
    
    # Add report options
    if args.html:
        pytest_args.extend([
            "--html", f"{config.report_dir}/test_report.html",
            "--self-contained-html"
        ])
    
    # Add parallel execution
    if args.parallel:
        pytest_args.extend(["-n", str(config.parallel_workers)])
    
    # Add test selection
    if args.smoke:
        pytest_args.append("-m smoke")
    elif args.recorded:
        pytest_args.append("-m recorded")
    
    if args.test:
        pytest_args.append(args.test)
    
    # Add any additional pytest arguments
    pytest_args.extend(args.pytest_args)
    
    # Run tests
    return run_pytest(pytest_args)


if __name__ == "__main__":
    sys.exit(main())