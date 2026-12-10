'''scrape_multiple_pages.py does the same scraping that scrape.py does, but it scrapes it can 
scrape more than the very first page. For this part of the pipeline, I chose to have it only scrape
5 pages to get 100 rows just for simplicity sake for the next parts of the pipelline.'''

import os
from playwright.sync_api import Playwright, sync_playwright
from scrape import cache_page, create_page, scrape_result
import pandas as pd

PAGE_CACHE = "/workspace/5-web/cache/"
EXPANDED_URL = "https://catalog.data.gov/dataset/?q={search}&sort=relevance"

def scrape_datagov_expanded(
    playwright: Playwright,
    search: str,
    ignore_cache: bool = False,
    max_results: int = 100,
) -> list[dict]:
    '''this function scrapes the data.gov page for a given search term and returns a list of dictionaries containing the 
    scraped data.'''
    browser, context, page = create_page(playwright, headless=True)
    cache_file = os.path.join(PAGE_CACHE, f"datagov-{search}-expanded.html")
    url = EXPANDED_URL.format(search=search)

    cache_page(page, cache_file, url, ignore_cache)
    page.wait_for_selector("#search-results")

    if not ignore_cache and os.path.exists(cache_file):
        # The cached file may be the original page or an already expanded page.
        pass
    else:
        for expansion in range(4):
            more_results = page.get_by_role("button", name="Show more results")
            if more_results.count() == 0:
                break

            previous_count = page.locator("#search-results > section > ul > li").count()
            more_results.click()
            page.wait_for_function(
                "oldCount => document.querySelectorAll('#search-results > section > ul > li').length > oldCount",
                arg=previous_count,
            )

        os.makedirs(PAGE_CACHE, exist_ok=True)
        with open(cache_file, "w", encoding="utf-8") as file:
            file.write(page.content())

    result_count = page.locator("#search-results > section > ul > li").count()
    items = []

    for i in range(1, min(result_count, max_results) + 1):
        item = scrape_result(page, i)
        if item:
            items.append(item)

    context.close()
    browser.close()
    return items

if __name__ == "__main__":
    '''smoke test to see if the expanded scraping works.'''
    with sync_playwright() as playwright:
        items = scrape_datagov_expanded(playwright, "data", ignore_cache=False)

    df = pd.json_normalize(items)
    pd.set_option("display.max_columns", None)
    pd.set_option("display.max_rows", None)
    print(df)


