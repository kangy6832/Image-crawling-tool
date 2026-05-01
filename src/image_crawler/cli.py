"""Command-line interface helpers."""

from __future__ import annotations

import argparse
from pathlib import Path

from .crawler import search_images
from .downloader import download_images
from .utils import split_keywords


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Search and download images by keyword.")
    parser.add_argument("keywords", nargs="*", help="Keyword or keywords to search images for")
    parser.add_argument("-n", "--max-results", type=int, help="Number of images to download")
    parser.add_argument("-o", "--output-dir", help="Directory to save downloaded images")
    parser.add_argument("-r", "--retries", type=int, default=3, help="Retry count for each image download")
    return parser


def prompt_download_count(default: int = 10) -> int:
    raw_value = input(f"请输入要下载的图片数量（默认 {default}）: ").strip()
    if not raw_value:
        return default

    try:
        count = int(raw_value)
    except ValueError:
        print("输入无效，已使用默认数量。")
        return default

    if count < 1:
        print("下载数量必须大于 0，已使用默认数量。")
        return default

    return count


def prompt_output_dir(default: str = "downloads") -> Path:
    raw_value = input(f"请输入图片保存目录（默认 {default}）: ").strip()
    return Path(raw_value or default)


def prompt_keywords() -> list[str]:
    print("请选择模式:")
    print("1. 单个关键词")
    print("2. 批量关键词（逗号分隔）")
    choice = input("请输入 1 或 2: ").strip()

    if choice == "2":
        raw_text = input("请输入多个关键词，使用逗号分隔: ").strip()
        keywords = split_keywords(raw_text)
        if keywords:
            return keywords
        print("关键词不能为空，已切换为单个关键词模式。")

    keyword = input("请输入要搜索的关键词: ").strip()
    return [keyword] if keyword else []


def prompt_max_results(default: int = 10) -> int:
    return prompt_download_count(default=default)


def run() -> None:
    parser = build_parser()
    args = parser.parse_args()

    if args.keywords:
        keywords = split_keywords(",".join(args.keywords))
    else:
        keywords = prompt_keywords()

    if not keywords:
        print("关键词不能为空。")
        return

    max_results = args.max_results if args.max_results is not None else prompt_max_results()
    output_dir = Path(args.output_dir) if args.output_dir else prompt_output_dir()

    for keyword in keywords:
        print(f"正在搜索: {keyword}")
        urls = search_images(keyword, max_results=max_results)

        if not urls:
            print("没有找到可下载的图片链接。")
            continue

        saved_files = download_images(urls, keyword=keyword, output_dir=output_dir, retries=args.retries)

        print(f"找到 {len(urls)} 个图片链接，成功下载 {len(saved_files)} 张图片。")
        for file_path in saved_files:
            print(file_path)
