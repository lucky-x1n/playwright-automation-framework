import os
from typing import Optional
from dotenv import load_dotenv

load_dotenv()


class Config:
    """Configuration management for the framework."""
    
    _instance: Optional["Config"] = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        # Browser settings
        self.browser = os.getenv("BROWSER", "chromium")
        self.headless = os.getenv("HEADLESS", "True").lower() == "true"
        self.slow_mo = int(os.getenv("SLOW_MO", "100"))
        self.viewport_width = int(os.getenv("VIEWPORT_WIDTH", "1920"))
        self.viewport_height = int(os.getenv("VIEWPORT_HEIGHT", "1080"))
        
        # Timeout settings (in milliseconds)
        self.navigation_timeout = int(os.getenv("NAVIGATION_TIMEOUT", "30000"))
        self.action_timeout = int(os.getenv("ACTION_TIMEOUT", "10000"))
        self.expect_timeout = int(os.getenv("EXPECT_TIMEOUT", "10000"))
        
        # Test target
        self.base_url = os.getenv("BASE_URL", "https://example.com")
        
        # Output directories
        self.report_dir = os.getenv("REPORT_DIR", "reports")
        self.screenshot_dir = os.getenv("SCREENSHOT_DIR", "screenshots")
        self.log_dir = os.getenv("LOG_DIR", "logs")
        
        # Parallel testing
        self.parallel_workers = int(os.getenv("PARALLEL_WORKERS", "1"))
        
        # Ensure directories exist
        self._create_directories()
    
    def _create_directories(self):
        """Create necessary directories if they don't exist."""
        os.makedirs(self.report_dir, exist_ok=True)
        os.makedirs(self.screenshot_dir, exist_ok=True)
        os.makedirs(self.log_dir, exist_ok=True)
    
    @property
    def browser_type(self) -> str:
        """Get browser type for Playwright."""
        return self.browser.lower()
    
    @property
    def viewport_size(self) -> dict:
        """Get viewport size as dict."""
        return {"width": self.viewport_width, "height": self.viewport_height}
    
    def __repr__(self) -> str:
        return (f"Config(browser={self.browser}, headless={self.headless}, "
                f"base_url={self.base_url})")


config = Config()