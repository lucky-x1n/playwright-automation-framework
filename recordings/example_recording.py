#!/usr/bin/env python3
"""
Example recording from Playwright Codegen.
This simulates what Playwright would generate when recording user actions.
"""

from playwright.sync_api import sync_playwright

def run(playwright):
    browser = playwright.chromium.launch(headless=False)
    context = browser.new_context()
    page = context.new_page()
    
    # Navigate to example.com
    page.goto("https://example.com")
    
    # Click on a link (if exists)
    page.get_by_role("link", name="More information...").click()
    
    # Go back
    page.go_back()
    
    # Take a screenshot
    page.screenshot(path="example_screenshot.png")
    
    # Close browser
    context.close()
    browser.close()

with sync_playwright() as playwright:
    run(playwright)