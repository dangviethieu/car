"""HTTP client dùng chung cho crawler: rate limit theo domain, retry + backoff, cache đĩa.

Quy tắc CLAUDE.md mục 4.5: tối đa ~1 request / 2–3 giây mỗi domain, User-Agent rõ ràng.
"""

from __future__ import annotations

import hashlib
import logging
import os
import time
from pathlib import Path
from urllib.parse import urlsplit

import httpx

log = logging.getLogger(__name__)

USER_AGENT = "Mozilla/5.0 (compatible; xe-gia-bot/0.1; car price research)"
MIN_INTERVAL_S = 2.5
CACHE_DIR = Path(__file__).resolve().parent / ".cache"


class FetchError(RuntimeError):
    pass


class Fetcher:
    def __init__(
        self,
        *,
        min_interval: float = MIN_INTERVAL_S,
        retries: int = 3,
        cache_ttl: float | None = None,
        timeout: float = 30.0,
    ) -> None:
        """cache_ttl: số giây giữ cache đĩa (dùng khi phát triển). None = lấy từ env
        CRAWLER_CACHE_TTL, mặc định 0 = không cache."""
        self.min_interval = min_interval
        self.retries = retries
        self.cache_ttl = float(os.environ.get("CRAWLER_CACHE_TTL", 0)) if cache_ttl is None else cache_ttl
        self._last: dict[str, float] = {}
        self._client = httpx.Client(
            headers={"User-Agent": USER_AGENT, "Accept-Language": "vi,en;q=0.8"},
            timeout=timeout,
            follow_redirects=True,
        )

    def __enter__(self) -> Fetcher:
        return self

    def __exit__(self, *exc: object) -> None:
        self._client.close()

    def get_text(self, url: str) -> str:
        cached = self._cache_read(url)
        if cached is not None:
            return cached
        delay = 2.0
        for attempt in range(1, self.retries + 1):
            self._throttle(url)
            try:
                resp = self._client.get(url)
            except httpx.TransportError as e:
                err: str = f"{type(e).__name__}: {e}"
            else:
                if resp.status_code == 200:
                    self._cache_write(url, resp.text)
                    return resp.text
                if resp.status_code not in (429, 500, 502, 503, 504):
                    raise FetchError(f"GET {url} -> HTTP {resp.status_code}")
                err = f"HTTP {resp.status_code}"
            log.warning("GET %s thất bại (%s), lần %d/%d", url, err, attempt, self.retries)
            if attempt < self.retries:
                time.sleep(delay)
                delay *= 2
        raise FetchError(f"GET {url} thất bại sau {self.retries} lần: {err}")

    def _throttle(self, url: str) -> None:
        host = urlsplit(url).hostname or ""
        wait = self._last.get(host, 0) + self.min_interval - time.monotonic()
        if wait > 0:
            time.sleep(wait)
        self._last[host] = time.monotonic()

    def _cache_path(self, url: str) -> Path:
        return CACHE_DIR / (hashlib.sha256(url.encode()).hexdigest()[:24] + ".html")

    def _cache_read(self, url: str) -> str | None:
        if self.cache_ttl <= 0:
            return None
        p = self._cache_path(url)
        if p.exists() and time.time() - p.stat().st_mtime < self.cache_ttl:
            log.info("cache hit %s", url)
            return p.read_text(encoding="utf-8")
        return None

    def _cache_write(self, url: str, text: str) -> None:
        if self.cache_ttl <= 0:
            return
        CACHE_DIR.mkdir(parents=True, exist_ok=True)
        self._cache_path(url).write_text(text, encoding="utf-8")
