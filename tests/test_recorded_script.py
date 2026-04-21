"""
Test generated from Playwright recording.
This shows how recorded scripts can be integrated as tests.
"""

import re
import pytest
from playwright.sync_api import Page, expect


@pytest.mark.recorded
def test_recorded_scenario_1(page: Page):
    """Test generated from Playwright recording."""
    # Navigate to example.com
    page.goto("https://example.com")
    
    # Click on a link (if exists)
    more_info_link = page.get_by_role("link", name="More information...")
    
    if more_info_link.is_visible():
        more_info_link.click()
        # Go back
        page.go_back()
    else:
        # If link doesn't exist, just verify we're on the page
        expect(page).to_have_title("Example Domain")
    
    # Take a screenshot
    page.screenshot(path="screenshots/recorded_test.png")


@pytest.mark.recorded
def test_recorded_google_search(page: Page):
    """Example of a recorded search test."""
    # Navigate to Google
    page.goto("https://www.google.com")
    
    # Accept cookies if present
    try:
        accept_button = page.get_by_role("button", name="Accept all")
        if accept_button.is_visible(timeout=5000):
            accept_button.click()
    except:
        pass  # Cookie dialog not present
    
    # Search for something
    search_box = page.locator("textarea[name='q']")
    search_box.fill("Playwright testing")
    search_box.press("Enter")
    
    # Wait for results
    expect(page).to_have_url(re.compile(r".*search.*"))
    
    # Verify results
    results = page.locator("div.g")
    expect(results.first).to_be_visible()
    
    # Take screenshot of results
    page.screenshot(path="screenshots/google_search_results.png")


@pytest.mark.recorded
def test_recorded_form_submission(page: Page):
    """Example of a recorded form submission test."""
    # Navigate to test form
    page.goto("https://httpbin.org/forms/post")
    
    # Fill the form
    page.locator("input[name='custname']").fill("Test User")
    page.locator("input[name='custtel']").fill("555-1234")
    page.locator("input[name='custemail']").fill("test@example.com")
    
    # Select pizza size
    page.locator("input[value='medium']").check()
    
    # Add toppings
    page.locator("input[name='topping'][value='bacon']").check()
    page.locator("input[name='topping'][value='cheese']").check()
    
    # Select delivery time
    page.locator("select[name='delivery']").select_option("12:30")
    
    # Add comments
    page.locator("textarea[name='comments']").fill("Extra cheese please!")
    
    # Submit form
    page.locator("button[type='submit']").click()
    
    # Verify submission
    expect(page).to_have_url("https://httpbin.org/post")
    
    # Check response contains our data
    response_text = page.locator("pre").text_content()
    assert "Test User" in response_text
    assert "Extra cheese please!" in response_text


if __name__ == "__main__":
    # Allow running tests directly for debugging
    pytest.main([__file__, "-v"])