"""Configuration module for Amazon scraper."""

import os
from dataclasses import dataclass, field


@dataclass
class Config:
    """Configuration settings for the Amazon scraper."""

    MAX_PRODUCTS: int = 50
    MIN_DELAY: float = 8.0
    MAX_DELAY: float = 15.0

    PROXY_PROVIDER: str = ""
    PROXY_USERNAME: str = ""
    PROXY_PASSWORD: str = ""

    BASE_URL: str = "https://www.amazon.com/best-sellers-electric-toothbrushes/s?k=electric+toothbrush"
    DB_PATH: str = "database/products.db"

    def __post_init__(self):
        """Read environment variables for proxy settings."""
        self.PROXY_PROVIDER = os.getenv("PROXY_PROVIDER", "")
        self.PROXY_USERNAME = os.getenv("PROXY_USERNAME", "")
        self.PROXY_PASSWORD = os.getenv("PROXY_PASSWORD", "")


config = Config()
