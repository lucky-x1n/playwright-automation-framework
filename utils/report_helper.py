"""
Report helper utilities for the framework.
"""

import json
import time
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Any, Optional

from config import config


class ReportHelper:
    """Helper class for generating test reports."""
    
    def __init__(self):
        self.report_dir = Path(config.report_dir)
        self.report_dir.mkdir(exist_ok=True)
        self.test_results: List[Dict[str, Any]] = []
    
    def add_test_result(self, test_name: str, status: str, duration: float,
                       error_message: Optional[str] = None,
                       screenshot_path: Optional[str] = None):
        """Add a test result to the report."""
        result = {
            "test_name": test_name,
            "status": status,  # "passed", "failed", "skipped"
            "duration": duration,
            "timestamp": datetime.now().isoformat(),
            "browser": config.browser,
            "headless": config.headless,
            "viewport": config.viewport_size,
            "base_url": config.base_url
        }
        
        if error_message:
            result["error_message"] = error_message
        
        if screenshot_path and Path(screenshot_path).exists():
            result["screenshot"] = screenshot_path
        
        self.test_results.append(result)
    
    def generate_json_report(self, filename: str = "test_report.json") -> Path:
        """Generate a JSON report file."""
        report_data = {
            "summary": self._generate_summary(),
            "tests": self.test_results,
            "environment": {
                "browser": config.browser,
                "headless": config.headless,
                "viewport": config.viewport_size,
                "base_url": config.base_url,
                "timestamp": datetime.now().isoformat()
            }
        }
        
        report_path = self.report_dir / filename
        with open(report_path, 'w', encoding='utf-8') as f:
            json.dump(report_data, f, indent=2, ensure_ascii=False)
        
        return report_path
    
    def generate_markdown_report(self, filename: str = "test_report.md") -> Path:
        """Generate a Markdown report file."""
        summary = self._generate_summary()
        
        report_path = self.report_dir / filename
        with open(report_path, 'w', encoding='utf-8') as f:
            f.write("# Test Execution Report\n\n")
            f.write(f"**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
            
            f.write("## Summary\n")
            f.write(f"- **Total Tests:** {summary['total']}\n")
            f.write(f"- **Passed:** {summary['passed']}\n")
            f.write(f"- **Failed:** {summary['failed']}\n")
            f.write(f"- **Skipped:** {summary['skipped']}\n")
            f.write(f"- **Success Rate:** {summary['success_rate']:.1f}%\n")
            f.write(f"- **Total Duration:** {summary['total_duration']:.2f}s\n\n")
            
            f.write("## Environment\n")
            f.write(f"- **Browser:** {config.browser}\n")
            f.write(f"- **Headless Mode:** {config.headless}\n")
            f.write(f"- **Viewport:** {config.viewport_width}x{config.viewport_height}\n")
            f.write(f"- **Base URL:** {config.base_url}\n\n")
            
            f.write("## Test Results\n")
            f.write("| Test Name | Status | Duration (s) | Error |\n")
            f.write("|-----------|--------|--------------|-------|\n")
            
            for test in self.test_results:
                test_name = test['test_name']
                status = test['status']
                duration = test['duration']
                error = test.get('error_message', '')
                
                status_emoji = "✅" if status == "passed" else "❌" if status == "failed" else "⚠️"
                f.write(f"| {test_name} | {status_emoji} {status} | {duration:.2f} | {error[:50]} |\n")
        
        return report_path
    
    def _generate_summary(self) -> Dict[str, Any]:
        """Generate summary statistics."""
        total = len(self.test_results)
        passed = len([t for t in self.test_results if t['status'] == 'passed'])
        failed = len([t for t in self.test_results if t['status'] == 'failed'])
        skipped = len([t for t in self.test_results if t['status'] == 'skipped'])
        total_duration = sum(t['duration'] for t in self.test_results)
        
        success_rate = (passed / total * 100) if total > 0 else 0
        
        return {
            "total": total,
            "passed": passed,
            "failed": failed,
            "skipped": skipped,
            "success_rate": success_rate,
            "total_duration": total_duration
        }
    
    def clear_results(self):
        """Clear all stored test results."""
        self.test_results.clear()


# Global instance for easy access
report_helper = ReportHelper()