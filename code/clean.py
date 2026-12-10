'''clean.py cleans the data scraped from scrape_multiple_pages.py by stripping unnecessary words
and whitespace, removes banner_type, drops duplicates, and joins resources together. It also puts 
everything together into a nice dataframe.'''

import pandas as pd
from playwright.sync_api import sync_playwright
from scrape_multiple_pages import scrape_datagov_expanded

def clean_datagov(items: list[dict]) -> pd.DataFrame:
    '''this function cleans the data scraped from scrape_multiple_pages.py by stripping unnecessary words and whitespace, 
    removes banner_type, drops duplicates, and joins resources together.'''
    df = pd.json_normalize(items)

    if "banner_type" in df.columns:
        df = df.drop(columns=["banner_type"])

    text_columns = [
        "title",
        "link",
        "organization",
        "last_updated",
        "description",
        "dataset_resources",
    ]

    for column in text_columns:
        if column in df.columns:
            df[column] = df[column].apply(
                lambda value: value.strip() if isinstance(value, str) else value
            )

    if "dataset_resources" in df.columns:
        df["dataset_resources"] = df["dataset_resources"].apply(
            lambda resources: ", ".join(resource.strip() for resource in resources)
            if isinstance(resources, list)
            else resources
        )

    if "last_updated" in df.columns:
        date_text = df["last_updated"].astype("string").str.strip()
        date_text = date_text.str.replace(
            "Dataset Last Updated:",
            "",
            regex=False,
        ).str.strip()

        df["last_updated"] = pd.to_datetime(
            date_text,
            format="mixed",
            errors="coerce",
        )

    if "title" in df.columns:
        df = df.dropna(subset=["title"])

    df = df.drop_duplicates()

    return df

if __name__ == "__main__":
    with sync_playwright() as playwright:
        items = scrape_datagov_expanded(
            playwright,
            "data",
            ignore_cache=False,
            max_results=100,
        )

    cleaned_df = clean_datagov(items)

    pd.set_option("display.max_columns", None)
    pd.set_option("display.max_rows", None)
    pd.set_option("display.max_colwidth", None)

    print(cleaned_df)
    print(f"\nCleaned rows: {len(cleaned_df)}")
