"""Image download helpers."""

from __future__ import annotations

import time
from pathlib import Path
from urllib.parse import urlparse

import requests
from PIL import Image

from .utils import slugify


def _guess_extension(content_type: str | None, url: str) -> str:
    if content_type:
        content_type = content_type.split(";", 1)[0].strip().lower()
        if content_type == "image/jpeg":
            return ".jpg"
        if content_type == "image/png":
            return ".png"
        if content_type == "image/gif":
            return ".gif"
        if content_type == "image/webp":
            return ".webp"

    suffix = Path(urlparse(url).path).suffix.lower()
    return suffix if suffix in {".jpg", ".jpeg", ".png", ".gif", ".webp"} else ".jpg"


def download_image(url: str, save_path: Path, retries: int = 3) -> Path:
    headers = {
        "User-Agent": (
            "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
            "(KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
        )
    }
    last_error: Exception | None = None

    for attempt in range(1, retries + 1):
        target_path: Path | None = None
        try:
            response = requests.get(url, headers=headers, timeout=30)
            response.raise_for_status()

            extension = _guess_extension(response.headers.get("content-type"), url)
            target_path = save_path.with_suffix(extension)
            target_path.parent.mkdir(parents=True, exist_ok=True)

            with target_path.open("wb") as file_handle:
                file_handle.write(response.content)

            with Image.open(target_path) as image:
                image.verify()

            return target_path
        except Exception as error:
            last_error = error
            if target_path is not None and target_path.exists():
                target_path.unlink(missing_ok=True)
            if attempt < retries:
                time.sleep(0.5 * attempt)

    if last_error is not None:
        raise last_error

    raise RuntimeError("下载失败")


def download_images(urls: list[str], keyword: str, output_dir: Path, retries: int = 3) -> list[Path]:
    safe_keyword = slugify(keyword)
    output_dir.mkdir(parents=True, exist_ok=True)

    saved_files: list[Path] = []
    unique_urls: list[str] = []
    seen_urls: set[str] = set()

    for url in urls:
        if url in seen_urls:
            continue
        seen_urls.add(url)
        unique_urls.append(url)

    for index, url in enumerate(unique_urls, start=1):
        base_path = output_dir / f"{safe_keyword}_{index:03d}"
        try:
            saved_files.append(download_image(url, base_path, retries=retries))
        except Exception:
            continue

    return saved_files
