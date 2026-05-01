"""Core crawling logic."""

from __future__ import annotations

import re
from html import unescape
from urllib.parse import quote_plus

import requests


IMAGE_URL_PATTERN = re.compile(r'"murl":"(.*?)"')


def search_images(keyword: str, max_results: int = 10) -> list[str]:
    search_url = f"https://www.bing.com/images/search?q={quote_plus(keyword)}"
    headers = {
        "User-Agent": (
            "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
            "(KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
        )
    }

    response = requests.get(search_url, headers=headers, timeout=20)
    response.raise_for_status()

    html_text = unescape(response.text)
    matches = IMAGE_URL_PATTERN.findall(html_text)
    urls: list[str] = []
    seen: set[str] = set()

    for match in matches:
        image_url = unescape(match.replace("\\u002f", "/").replace("\\/", "/"))
        if image_url in seen:
            continue
        seen.add(image_url)
        urls.append(image_url)
        if len(urls) >= max_results:
            break

    return urls
