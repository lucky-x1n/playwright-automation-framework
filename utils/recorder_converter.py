#!/usr/bin/env python3
"""
Playwright Recording Converter

This tool converts Playwright recorded scripts (from Codegen) into pytest test cases.
It preserves the direct Playwright API calls while adding pytest fixture integration.

Usage:
    python recorder_converter.py input_script.py [output_test.py]
    
Example:
    python recorder_converter.py recordings/search_recording.py tests/test_search.py
"""

import ast
import re
import sys
from pathlib import Path
from typing import List, Optional


class RecorderConverter:
    """Convert Playwright recorded scripts to pytest tests."""
    
    def __init__(self, add_page_fixture: bool = True):
        self.add_page_fixture = add_page_fixture
        self.test_counter = 0
    
    def convert(self, input_path: Path, output_path: Optional[Path] = None) -> Path:
        """Convert a recorded script to a pytest test file."""
        # Read input file
        with open(input_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Parse and convert
        converted = self._convert_content(content)
        
        # Determine output path
        if output_path is None:
            output_path = input_path.parent.parent / "tests" / f"test_{input_path.stem}.py"
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        # Write output
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(converted)
        
        print(f"Converted: {input_path} -> {output_path}")
        return output_path
    
    def _convert_content(self, content: str) -> str:
        """Convert script content to pytest test."""
        lines = content.splitlines()
        converted_lines = []
        
        # Add imports
        converted_lines.append("import pytest")
        converted_lines.append("from playwright.sync_api import Page, expect")
        converted_lines.append("")
        
        # Find the main function or script
        in_main = False
        main_lines = []
        
        for line in lines:
            # Skip Playwright imports (we'll use fixtures)
            if line.startswith("from playwright") or line.startswith("import playwright"):
                continue
            
            # Skip sync_playwright() context manager
            if "sync_playwright" in line:
                in_main = True
                continue
            
            # Skip lines inside the context manager
            if in_main:
                if line.strip() == "":
                    continue
                # Check for closing brace
                if line.strip() == "}":
                    in_main = False
                    continue
                # Indent and collect
                main_lines.append(line[4:] if line.startswith("    ") else line)
                continue
            
            # Keep other lines (comments, etc.)
            converted_lines.append(line)
        
        # If we found main lines, convert them to test function
        if main_lines:
            self.test_counter += 1
            test_name = f"test_recorded_scenario_{self.test_counter}"
            
            converted_lines.append("")
            converted_lines.append("@pytest.mark.recorded")
            if self.add_page_fixture:
                converted_lines.append(f"def {test_name}(page: Page):")
                converted_lines.append(f'    """Test generated from Playwright recording."""')
                # Replace 'page.' references (they should already be there)
                for main_line in main_lines:
                    converted_lines.append(f"    {main_line}")
            else:
                converted_lines.append(f"def {test_name}():")
                converted_lines.append(f'    """Test generated from Playwright recording."""')
                converted_lines.append("    from playwright.sync_api import sync_playwright")
                converted_lines.append("    with sync_playwright() as p:")
                converted_lines.append("        browser = p.chromium.launch(headless=True)")
                converted_lines.append("        context = browser.new_context()")
                converted_lines.append("        page = context.new_page()")
                for main_line in main_lines:
                    converted_lines.append(f"        {main_line}")
                converted_lines.append("        context.close()")
                converted_lines.append("        browser.close()")
        else:
            # No main function found, wrap entire script
            self.test_counter += 1
            test_name = f"test_recorded_script_{self.test_counter}"
            
            converted_lines.append("")
            converted_lines.append("@pytest.mark.recorded")
            converted_lines.append(f"def {test_name}(page: Page):")
            converted_lines.append(f'    """Test generated from Playwright recording."""')
            
            # Add all non-import lines
            for line in lines:
                if not (line.startswith("from ") or line.startswith("import ") or "sync_playwright" in line):
                    if line.strip():
                        converted_lines.append(f"    {line}")
                    else:
                        converted_lines.append(line)
        
        return "\n".join(converted_lines)
    
    def batch_convert(self, input_dir: Path, output_dir: Path, pattern: str = "*.py"):
        """Convert all recording files in a directory."""
        input_files = list(input_dir.glob(pattern))
        output_paths = []
        
        for input_file in input_files:
            if input_file.name.startswith("test_"):
                continue  # Skip test files
            
            output_file = output_dir / f"test_{input_file.stem}.py"
            try:
                self.convert(input_file, output_file)
                output_paths.append(output_file)
            except Exception as e:
                print(f"Error converting {input_file}: {e}")
        
        return output_paths


def main():
    """Command line interface."""
    if len(sys.argv) < 2:
        print("Usage: python recorder_converter.py <input_file> [output_file]")
        print("       python recorder_converter.py --batch <input_dir> <output_dir>")
        sys.exit(1)
    
    converter = RecorderConverter()
    
    if sys.argv[1] == "--batch":
        if len(sys.argv) < 4:
            print("Usage: python recorder_converter.py --batch <input_dir> <output_dir>")
            sys.exit(1)
        
        input_dir = Path(sys.argv[2])
        output_dir = Path(sys.argv[3])
        
        if not input_dir.exists():
            print(f"Input directory does not exist: {input_dir}")
            sys.exit(1)
        
        print(f"Batch converting files from {input_dir} to {output_dir}")
        converter.batch_convert(input_dir, output_dir)
    else:
        input_path = Path(sys.argv[1])
        
        if not input_path.exists():
            print(f"Input file does not exist: {input_path}")
            sys.exit(1)
        
        output_path = None
        if len(sys.argv) > 2:
            output_path = Path(sys.argv[2])
        
        converter.convert(input_path, output_path)


if __name__ == "__main__":
    main()