# IST356_Project
Final project for IST 356

This program scrapes a list of datasets from multiple pages from the website, "data.gov". The list of datasets are then compiled into a new and cleaned dataset with various columns (title, link, organization, last_updated, description, and dataset_resources). A user can enter this program in streamlit to access a dashboard in which they can search any word and get a dataframe of the resulting datasets that have the searched word in their title.

Streamlit.py is the finished product in which everything is put together, however it does rely on imports from the other files (scrape.py, scrape_multiple_pages.py, and clean.py). The other files can be run individually but they only display a specific part of the pipeline rather than the full product. To run the finished program, open streamlit.py in the code folder and click "Streamlit Run: Current File" in the "Run and Debug" option on the VSCode activity bar. It will then move to a streamlit where a user can use the dashboard to search various key words from titles and receive a dataframe of relating datasets.

The data source used is "data.gov".

This project used AI (Copilot) for more complicated procedures such as figuring out how to scrape
multiple pages at a time and getting assistance with creating the dashboard in streamlit, as
well as fine tuning.


