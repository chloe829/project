'''scrape.py scrapes the very first page of data.gov using a variety of different selectors. This
part of the pipeline was more focused on testing out the scraping and pulling out all possible 
selectors for the time being.'''

import os
from playwright.sync_api import Playwright, sync_playwright
import pandas as pd

# selectors for scraping the data.gov page
PAGE_CACHE = "/workspace/5-web/cache/"
BASE_URL = "https://catalog.data.gov/dataset/?q={search}&sort=popularity&page=1"
BANNER_TYPE_SELECTOR = '#search-results > section > ul > li:nth-child({i}) > div > div.dataset-org-banner.organization-datasets__body--state > span.dataset-org-banner__type'
TITLE_SELECTOR = '#search-results > section > ul > li:nth-child({i}) > div > div.dataset-content > div.display-flex.flex-align-center.flex-wrap.margin-bottom-05.organization-datasets__heading > h2 > a'
ORGANIZATION_SELECTOR = '#search-results > section > ul > li:nth-child({i}) > div > div.dataset-content > ul.usa-collection__meta > li:nth-child(1) > a'
LAST_UPDATED_SELECTOR = '#search-results > section > ul > li:nth-child({i}) > div > div.dataset-content > ul.usa-collection__meta > li:nth-child(2)'
DESCRIPTION_SELECTOR = '#search-results > section > ul > li:nth-child({i}) > div > div.dataset-content > p'
DATASET_RESOURCES_SELECTOR = '#search-results > section > ul > li:nth-child({i}) > div > div.dataset-content > ul.dataset-resources a'

def create_page(playwright: Playwright, headless: bool = False):
    '''this function creates a new browser page using Playwright and returns the browser, context, and page objects.'''
    browser = playwright.chromium.launch(headless=headless)
    user_agent = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/58.0.3029.110 Safari/537.3"
    context = browser.new_context(user_agent=user_agent)
    return browser, context, context.new_page()

def cache_page(page, cache_file: str, url: str, ignore_cache: bool) -> None:
    '''this function caches the page content to a local file to avoid re-scraping the same page multiple times. 
    If the cache file already exists and ignore_cache is False, it will load the cached content instead of scraping 
    the page again.'''
    if not ignore_cache and os.path.exists(cache_file):
        print(f"Cache hit: {cache_file}")
        page.goto(f"file://{cache_file}")
        return

    print(f"Cache miss: {url}")
    page.goto(url)
    page.wait_for_selector("#search-results")

    os.makedirs(PAGE_CACHE, exist_ok=True)
    with open(cache_file, "w", encoding="utf-8") as file:
        file.write(page.content())


def scrape_result(page, i: int) -> dict | None:
    '''this function scrapes the data for a single result item on the data.gov page based on the provided index i. 
    It extracts the title, link, organization, last updated date, description, dataset resources, and banner.'''
    link = page.query_selector(TITLE_SELECTOR.format(i=i))
    if link is None:
        return None

    organization_element = page.query_selector(ORGANIZATION_SELECTOR.format(i=i))
    last_updated_element = page.query_selector(LAST_UPDATED_SELECTOR.format(i=i))
    description_element = page.query_selector(DESCRIPTION_SELECTOR.format(i=i))
    resource_elements = page.query_selector_all(DATASET_RESOURCES_SELECTOR.format(i=i))
    resources = []
    for resource_element in resource_elements:
        resource_format = resource_element.inner_text().strip()
        if resource_format and resource_format not in resources:
            resources.append(resource_format)

    banner_element = page.query_selector(BANNER_TYPE_SELECTOR.format(i=i))

    return {
        "title": link.inner_text(),
        "link": link.get_attribute("href"),
        "organization": organization_element.inner_text() if organization_element else None,
        "last_updated": last_updated_element.inner_text() if last_updated_element else None,
        "description": description_element.inner_text() if description_element else None,
        "dataset_resources": resources if resources else None,
        "banner_type": banner_element.inner_text() if banner_element else None,
    }


def scrape_datagov(playwright: Playwright, search: str, ignore_cache: bool = False, max_results: int = 20) -> list[dict]:
    '''this function scrapes the data.gov page for a given search term and returns a list of dictionaries containing
    the scraped data for each result item. It uses caching to avoid re-scraping the same page multiple times.'''
    browser, context, page = create_page(playwright)
    cache_file = os.path.join(PAGE_CACHE, f"datagov-{search}.html")
    url = BASE_URL.format(search=search)

    cache_page(page, cache_file, url, ignore_cache)
    page.wait_for_selector("#search-results")

    items = []
    result_count = page.locator("#search-results > section > ul > li").count()

    for i in range(1, min(result_count, max_results) + 1):
        item = scrape_result(page, i)
        if item:
            items.append(item)

    context.close()
    browser.close()
    return items

if __name__ == "__main__":
    '''this is a smoke test if the scraping works.'''
    with sync_playwright() as playwright:
        items = scrape_datagov(playwright, "data", ignore_cache=False)

    df = pd.json_normalize(items)
    print(df)



