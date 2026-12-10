'''streamlit.py puts the cleaned dataframe into a dashboard where users can search a keyword from
one of the titles of a dataset from data.gov and receive a dataframe of all the relating datasets
that may include that keyword in its title.'''

import os
import sys
import streamlit as st
from playwright.sync_api import sync_playwright
from clean import clean_datagov
from scrape_multiple_pages import scrape_datagov_expanded

MY_WORK_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, MY_WORK_DIR)

st.set_page_config(page_title="Data.gov Scraper", layout="wide")
st.title("Search Titles")

with st.form("title_search_form"):
    '''this form allows users to input a keyword to search for in the titles of datasets from data.gov.'''
    title_keyword = st.text_input(
        "Put in keyword of a title:",
        placeholder="Example: data",
    )
    submitted = st.form_submit_button("Search titles", type="primary")

@st.cache_data(show_spinner=False)
def load_cleaned_dataset():
    '''this function loads the cleaned dataset by scraping data.gov for datasets related to the keyword "data"'''
    with sync_playwright() as playwright:
        items = scrape_datagov_expanded(
            playwright,
            "data",
            ignore_cache=False,
            max_results=100,
        )
    return clean_datagov(items)

# this section handles the form submission and performs the search for titles containing the specified keyword
if submitted:
    if not title_keyword.strip():
        st.warning("Enter a keyword to search titles.")
    else:
        with st.spinner("Loading titles and searching the dataset..."):
            cleaned_df = load_cleaned_dataset()
            matches_mask = cleaned_df["title"].str.contains(
                title_keyword.strip(),
                case=False,
                na=False,
                regex=False,
            )
            st.session_state["title_matches"] = cleaned_df[matches_mask]
            st.session_state["title_search_keyword"] = title_keyword.strip()

# this section displays the search results if there are any matches found
if "title_matches" in st.session_state:
    matches = st.session_state["title_matches"]
    keyword = st.session_state["title_search_keyword"]
    st.write(f"{len(matches)} title(s) containing **{keyword}**")

    st.dataframe(matches, width="stretch", hide_index=True)

    csv_data = matches.to_csv(index=False).encode("utf-8")
    st.download_button(
        "Download matching rows as CSV",
        data=csv_data,
        file_name="datagov-title-matches.csv",
        mime="text/csv",
    )
