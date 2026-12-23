"""Browser management components using installed Google Chrome Stable."""

from object_scraper.infrastructure.browser.browser_manager import BrowserManager
from object_scraper.infrastructure.browser.chrome_detector import ChromeDetector
from object_scraper.infrastructure.browser.health_checker import BrowserHealthChecker
from object_scraper.infrastructure.browser.launcher import BrowserLauncher
from object_scraper.infrastructure.browser.profile_manager import BrowserProfileManager
from object_scraper.infrastructure.browser.session import BrowserSession

__all__ = [
    "BrowserHealthChecker",
    "BrowserLauncher",
    "BrowserManager",
    "BrowserProfileManager",
    "BrowserSession",
    "ChromeDetector",
]
