"""Smoke test the scrape-and-clean pipeline using the local cached page."""

import shutil
from pathlib import Path

from playwright.sync_api import sync_playwright

from clean import clean_datagov
import scrape_multiple_pages


def test_cached_scrape_and_clean_pipeline(monkeypatch, tmp_path):
    source_cache = (
        Path(__file__).resolve().parents[1]
        / "5-web"
        / "cache"
        / "datagov-data-expanded.html"
    )
    shutil.copyfile(source_cache, tmp_path / "datagov-data-expanded.html")
    monkeypatch.setattr(scrape_multiple_pages, "PAGE_CACHE", str(tmp_path))

    with sync_playwright() as playwright:
        items = scrape_multiple_pages.scrape_datagov_expanded(
            playwright,
            "data",
            max_results=100,
        )

    cleaned = clean_datagov(items)

    assert len(items) == 100
    assert not cleaned.empty
