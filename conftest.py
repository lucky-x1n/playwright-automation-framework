from typing import Generator
import sys
from pathlib import Path

# Add project root to Python path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

import pytest
from playwright.sync_api import Browser, BrowserContext, Page

from config import config


# Re-export fixtures
__all__ = ["browser", "context", "page"]


def pytest_addoption(parser):
    """Add custom command line options."""
    parser.addoption(
        "--browser",
        action="store",
        default=config.browser,
        help="Browser to run tests in: chromium, firefox, webkit"
    )
    parser.addoption(
        "--headless",
        action="store",
        default=str(config.headless),
        help="Run browser in headless mode: true or false"
    )
    parser.addoption(
        "--base-url",
        action="store",
        default=config.base_url,
        help="Base URL for tests"
    )


def pytest_configure(config):
    """Configure pytest with custom settings."""
    # Register custom markers
    config.addinivalue_line(
        "markers",
        "recorded: test generated from Playwright recording"
    )
    
    # Update configuration from command line
    if config.getoption("--browser"):
        config.option.browser = config.getoption("--browser")
    if config.getoption("--headless"):
        config.option.headless = config.getoption("--headless").lower() == "true"
    if config.getoption("--base-url"):
        config.option.base_url = config.getoption("--base-url")


@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """Capture test failure for screenshot."""
    outcome = yield
    report = outcome.get_result()
    
    # Check if test failed
    if report.when == "call" and report.failed:
        # Get page fixture if available
        page_fixture = item.funcargs.get("page")
        if page_fixture and isinstance(page_fixture, Page):
            # Mark page for screenshot
            page_fixture._test_failed = True
            page_fixture._test_name = item.name


@pytest.fixture(scope="session")
def browser() -> Generator[Browser, None, None]:
    """Session-level browser fixture."""
    from playwright.sync_api import sync_playwright
    
    with sync_playwright() as p:
        # Select browser type
        if config.browser_type == "chromium":
            browser = p.chromium.launch(
                headless=config.headless,
                slow_mo=config.slow_mo
            )
        elif config.browser_type == "firefox":
            browser = p.firefox.launch(
                headless=config.headless,
                slow_mo=config.slow_mo
            )
        elif config.browser_type == "webkit":
            browser = p.webkit.launch(
                headless=config.headless,
                slow_mo=config.slow_mo
            )
        else:
            raise ValueError(f"Unsupported browser: {config.browser_type}")
        
        yield browser
        browser.close()


@pytest.fixture(scope="function")
def context(browser: Browser) -> Generator[BrowserContext, None, None]:
    """Function-level context fixture."""
    context = browser.new_context(viewport=config.viewport_size)
    context.set_default_timeout(config.navigation_timeout)
    
    yield context
    context.close()


@pytest.fixture(scope="function")
def page(context: BrowserContext) -> Generator[Page, None, None]:
    """Function-level page fixture."""
    page = context.new_page()
    page.set_default_timeout(config.action_timeout)
    
    yield page
    
    # Take screenshot on failure
    if hasattr(page, "_test_failed") and page._test_failed:
        screenshot_path = f"{config.screenshot_dir}/failure_{page._test_name}.png"
        page.screenshot(path=screenshot_path, full_page=True)
    
    page.close()


@pytest.fixture(scope="function", autouse=True)
def setup_test(request, page: Page):
    """Auto-use fixture for test setup and teardown."""
    # Store test name on page for screenshot naming
    page._test_name = request.node.name
    page._test_failed = False
    
    # Navigate to base URL before each test
    if config.base_url:
        page.goto(config.base_url)
    
    yield
    
    # Cleanup after test
    pass


# Configure HTML report if pytest-html is available
try:
    import pytest_html
    
    @pytest.hookimpl(optionalhook=True)
    def pytest_html_results_table_header(cells):
        cells.insert(2, pytest_html.extras.html("Browser"))
        cells.insert(3, pytest_html.extras.html("Viewport"))
    
    @pytest.hookimpl(optionalhook=True)
    def pytest_html_results_table_row(report, cells):
        cells.insert(2, pytest_html.extras.html(config.browser))
        cells.insert(3, pytest_html.extras.html(
            f"{config.viewport_width}x{config.viewport_height}"
        ))
except ImportError:
    pass