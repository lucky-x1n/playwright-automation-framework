"""
Example tests using the framework without Page Object pattern.
These tests directly use Playwright API for maximum flexibility.
"""

import pytest
from playwright.sync_api import Page, expect


def test_navigation(page: Page):
    """Test basic navigation."""
    page.goto("https://example.com")
    
    # Check page title
    expect(page).to_have_title("Example Domain")
    
    # Check URL
    expect(page).to_have_url("https://example.com/")
    
    # Check heading
    heading = page.get_by_role("heading", name="Example Domain")
    expect(heading).to_be_visible()


def test_interaction(page: Page):
    """Test user interactions."""
    page.goto("https://example.com")
    
    # Find and click the "More information" link
    more_info_link = page.get_by_role("link", name="More information...")
    
    if more_info_link.is_visible():
        more_info_link.click()
        # Verify we navigated
        expect(page).not_to_have_url("https://example.com/")
        page.go_back()
    else:
        # Skip if link doesn't exist
        pytest.skip("'More information...' link not found")


def test_screenshot(page: Page):
    """Test screenshot capture."""
    page.goto("https://example.com")
    
    # Take screenshot
    screenshot_path = "screenshots/example_test.png"
    page.screenshot(path=screenshot_path)
    
    # Verify file was created
    import os
    assert os.path.exists(screenshot_path), "Screenshot file not created"


@pytest.mark.smoke
def test_smoke_check(page: Page):
    """Smoke test to verify basic functionality."""
    page.goto("https://example.com")
    
    # Quick checks
    assert page.title() == "Example Domain"
    assert "example" in page.url.lower()
    
    # Verify page is responsive
    content = page.content()
    assert len(content) > 100, "Page content too short"


def test_form_interaction(page: Page):
    """Test form filling and submission (using a test form if available)."""
    # Navigate to a test form page
    page.goto("https://httpbin.org/forms/post")
    
    # Fill form fields
    page.locator("input[name='custname']").fill("John Doe")
    page.locator("input[name='custtel']").fill("123-456-7890")
    page.locator("input[name='custemail']").fill("john@example.com")
    
    # Select radio button
    page.locator("input[value='small']").check()
    
    # Select checkbox
    page.locator("input[name='topping']").first.check()
    
    # Select from dropdown
    page.locator("select[name='delivery']").select_option("12:00")
    
    # Fill textarea
    page.locator("textarea[name='comments']").fill("Test comment")
    
    # Verify form values
    expect(page.locator("input[name='custname']")).to_have_value("John Doe")
    expect(page.locator("textarea[name='comments']")).to_have_value("Test comment")


if __name__ == "__main__":
    # Allow running tests directly for debugging
    pytest.main([__file__, "-v"])