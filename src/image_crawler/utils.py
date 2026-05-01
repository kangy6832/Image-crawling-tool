"""Shared utility helpers."""

from __future__ import annotations


def slugify(text: str) -> str:
	slug = "".join(character if character.isalnum() else "_" for character in text)
	slug = "_".join(part for part in slug.split("_") if part)
	return slug.lower() or "images"


def split_keywords(raw_text: str) -> list[str]:
	keywords = [part.strip() for part in raw_text.replace("，", ",").split(",")]
	return [keyword for keyword in keywords if keyword]
