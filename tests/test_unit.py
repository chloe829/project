"""Unit tests for the data cleaning and scraping helpers."""

import pandas as pd

from clean import clean_datagov
from scrape import (
    BANNER_TYPE_SELECTOR,
    DATASET_RESOURCES_SELECTOR,
    DESCRIPTION_SELECTOR,
    LAST_UPDATED_SELECTOR,
    ORGANIZATION_SELECTOR,
    TITLE_SELECTOR,
    scrape_result,
)


def test_clean_datagov_trims_normalizes_and_deduplicates_rows():
    item = {
        "title": " Dataset title ",
        "link": " /dataset/example ",
        "organization": " Example organization ",
        "last_updated": " Dataset Last Updated: 2024-01-02 ",
        "description": " A description ",
        "dataset_resources": [" CSV ", " JSON "],
        "banner_type": " Federal ",
    }

    cleaned = clean_datagov([item, item, {"title": None, "link": "/missing-title"}])

    assert len(cleaned) == 1
    row = cleaned.iloc[0]
    assert row["title"] == "Dataset title"
    assert row["link"] == "/dataset/example"
    assert row["organization"] == "Example organization"
    assert row["last_updated"] == pd.Timestamp("2024-01-02")
    assert row["description"] == "A description"
    assert row["dataset_resources"] == "CSV, JSON"
    assert "banner_type" not in cleaned.columns


class FakeElement:
    def __init__(self, text, href=None):
        self.text = text
        self.href = href

    def inner_text(self):
        return self.text

    def get_attribute(self, name):
        assert name == "href"
        return self.href


class FakePage:
    def __init__(self, elements, resources=()):
        self.elements = elements
        self.resources = resources

    def query_selector(self, selector):
        return self.elements.get(selector)

    def query_selector_all(self, selector):
        assert selector == DATASET_RESOURCES_SELECTOR.format(i=1)
        return self.resources


def test_scrape_result_extracts_fields_and_unique_resource_formats():
    page = FakePage(
        {
            TITLE_SELECTOR.format(i=1): FakeElement("Dataset", "/dataset/example"),
            ORGANIZATION_SELECTOR.format(i=1): FakeElement("Organization"),
            LAST_UPDATED_SELECTOR.format(i=1): FakeElement("Updated: today"),
            DESCRIPTION_SELECTOR.format(i=1): FakeElement("Description"),
            BANNER_TYPE_SELECTOR.format(i=1): FakeElement("Federal"),
        },
        resources=[
            FakeElement(" CSV "),
            FakeElement("CSV"),
            FakeElement(""),
            FakeElement("JSON"),
        ],
    )

    assert scrape_result(page, 1) == {
        "title": "Dataset",
        "link": "/dataset/example",
        "organization": "Organization",
        "last_updated": "Updated: today",
        "description": "Description",
        "dataset_resources": ["CSV", "JSON"],
        "banner_type": "Federal",
    }


def test_scrape_result_returns_none_when_title_is_missing():
    page = FakePage({})

    assert scrape_result(page, 1) is None
