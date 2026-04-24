"""Proxy manager module for handling proxy rotation and configuration."""

import os
from typing import List, Optional

from config import config


class ProxyManager:
    """Manages proxy list and rotation for Playwright browser automation."""

    def __init__(self) -> None:
        """Initialize ProxyManager with empty state."""
        self._proxies: List[dict] = []
        self._current_index: int = 0

    def _load_proxies(self) -> List[dict]:
        """Load proxies from PROXY_LIST environment variable.

        Proxy format: ip:port:username:password or ip:port (uses default credentials)

        Returns:
            List of proxy dictionaries with server, username, password keys.
        """
        proxy_list_env = os.getenv("PROXY_LIST", "").strip()

        if not proxy_list_env:
            return []

        proxies = []
        default_username = config.PROXY_USERNAME or "default_user"
        default_password = config.PROXY_PASSWORD or "default_pass"

        for proxy_str in proxy_list_env.split(","):
            proxy_str = proxy_str.strip()
            if not proxy_str:
                continue

            parts = proxy_str.split(":")

            if len(parts) == 4:
                # Full format: ip:port:username:password
                proxies.append({
                    "server": f"{parts[0]}:{parts[1]}",
                    "username": parts[2],
                    "password": parts[3],
                })
            elif len(parts) == 2:
                # Short format: ip:port (use default credentials)
                proxies.append({
                    "server": f"{parts[0]}:{parts[1]}",
                    "username": default_username,
                    "password": default_password,
                })

        return proxies

    def get_proxy(self) -> Optional[object]:
        """Get the current proxy in Playwright format.

        Returns:
            Proxy object with server, username, password attributes, or None if no proxies.
        """
        if not self._proxies:
            self._proxies = self._load_proxies()

        if not self._proxies:
            return None

        proxy_dict = self._proxies[self._current_index]
        return _PlaywrightProxy(
            server=f"http://{proxy_dict['server']}",
            username=proxy_dict["username"],
            password=proxy_dict["password"],
        )

    def rotate(self) -> Optional[object]:
        """Rotate to the next proxy in the list.

        Returns:
            Next proxy object in Playwright format, or None if no proxies.
        """
        if not self._proxies:
            self._proxies = self._load_proxies()

        if not self._proxies:
            return None

        self._current_index = (self._current_index + 1) % len(self._proxies)
        return self.get_proxy()


class _PlaywrightProxy:
    """Internal class representing a Playwright proxy configuration."""

    def __init__(self, server: str, username: str, password: str) -> None:
        """Initialize Playwright proxy.

        Args:
            server: Proxy server URL (e.g., http://192.168.1.1:8080).
            username: Proxy authentication username.
            password: Proxy authentication password.
        """
        self.server = server
        self.username = username
        self.password = password

    def __repr__(self) -> str:
        """Return string representation of proxy."""
        return f"_PlaywrightProxy(server={self.server!r}, username={self.username!r}, password={self.password!r})"
