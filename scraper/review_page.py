"""Review page controller for scraping Amazon product reviews."""

import random
from typing import Optional

from playwright.sync_api import sync_playwright

from proxy.manager import ProxyManager
from rate_limiter import RateLimiter


class ReviewPageController:
    """Controls review page interactions with human-like behavior simulation."""

    def __init__(
        self,
        proxy_manager: Optional[ProxyManager] = None,
        rate_limiter: Optional[RateLimiter] = None,
    ) -> None:
        """Initialize the review page controller.

        Args:
            proxy_manager: Proxy manager for IP rotation. Defaults to ProxyManager().
            rate_limiter: Rate limiter for request throttling. Defaults to RateLimiter().
        """
        self.proxy_manager = proxy_manager or ProxyManager()
        self.rate_limiter = rate_limiter or RateLimiter()

    def _human_like_scroll(self, page) -> None:
        """Simulate human-like scrolling behavior.

        Performs multiple scroll operations with randomized distances and
        delays to mimic natural user browsing patterns.

        Args:
            page: Playwright Page object.
        """
        for _ in range(random.randint(3, 6)):
            scroll_distance = random.randint(300, 800)
            page.evaluate(f"window.scrollBy(0, {scroll_distance})")
            page.wait_for_timeout(random.uniform(0.5, 1.5))

    def _human_like_move(self, page) -> None:
        """Simulate human-like mouse movement.

        Moves the mouse cursor to a random position on the page to
        create natural movement patterns.

        Args:
            page: Playwright Page object.
        """
        x = random.randint(100, 800)
        y = random.randint(200, 600)
        page.mouse.move(x, y)
        page.wait_for_timeout(random.uniform(0.2, 0.8))

    def open_review_page(self, product_url: str) -> Optional[dict]:
        """Open a product's review page and return browser resources.

        Launches a browser with anti-detection measures, navigates to the
        product page, clicks through to the reviews section, and returns
        the browser, context, and page as a dictionary.

        Args:
            product_url: Full Amazon product URL.

        Returns:
            Dictionary containing 'browser', 'context', and 'page' objects,
            or None if opening the review page fails.
        """
        with sync_playwright() as p:
            browser = p.chromium.launch(
                headless=True,
                args=[
                    "--disable-blink-features=AutomationControlled",
                    "--no-sandbox",
                    "--disable-dev-shm-usage",
                ],
            )

            proxy = self.proxy_manager.get_proxy()
            context_options = {
                "viewport": {"width": 1920, "height": 1080},
                "user_agent": (
                    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                    "AppleWebKit/537.36 (KHTML, like Gecko) "
                    "Chrome/120.0.0.0 Safari/537.36"
                ),
            }
            if proxy:
                context_options["proxy"] = proxy

            context = browser.new_context(**context_options)
            page = context.new_page()

            page.goto(product_url, wait_until="domcontentloaded")
            self.rate_limiter.sync_wait()

            try:
                see_all_reviews = page.locator("a:has-text('See all reviews')").first
                see_all_reviews.click()
                page.wait_for_load_state("networkidle")
                self._human_like_scroll(page)
            except Exception as e:
                print(f"Could not find 'See all reviews': {e}")
                return None

            return {"browser": browser, "context": context, "page": page}

    def load_more_reviews(self, page, max_pages: int = 10) -> None:
        """Scroll and click to load more reviews on the page.

        Performs human-like scrolling and mouse movements, then attempts
        to find and click 'Load more results' or 'See more reviews' buttons.
        Continues for up to max_pages iterations.

        Args:
            page: Playwright Page object.
            max_pages: Maximum number of load-more operations. Defaults to 10.
        """
        for _ in range(max_pages):
            try:
                self._human_like_scroll(page)
                self._human_like_move(page)

                load_more = page.locator(
                    "span:has-text('Load more results'), "
                    "button:has-text('See more reviews')"
                )
                if load_more.count() > 0:
                    load_more.first.click()
                    page.wait_for_load_state("networkidle")
                    self.rate_limiter.sync_wait()
                else:
                    break
            except Exception as e:
                print(f"Error loading more reviews: {e}")
                break