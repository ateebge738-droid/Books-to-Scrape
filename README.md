Books to Scrape – Web Scraper
=============================

Overview
--------
This project is a Python web scraper for Books to Scrape (httpsbooks.toscrape.com), 
a demo site designed for practicing scraping techniques.  
The scraper extracts book details across all categories and pages, including

- Name
- Price
- Stock availability
- Star rating
- Description

All results are exported into a CSV file (books.csv).

Features
--------
- Scrapes all categories automatically (no manual URL building).
- Handles pagination until the last page of each category.
- Cleans relative URLs using urljoin for reliable link resolution.
- Deduplicates results to avoid repeated entries.
- Exports data to CSV with UTF-8 encoding.

Requirements
------------
- Python 3.8+
- Libraries
  - requests
  - requests-cache
  - beautifulsoup4
  - csv (built-in)

Install dependencies
    pip install requests requests-cache beautifulsoup4

Usage
-----
1. Clone or download this repository.
2. Run the scraper
       python scraper.py
3. After completion, check the output file
       books.csv

Project Structure
-----------------
.
├── scraper.py        # Main scraper script
├── books.csv         # Output dataset
└── readme.txt        # Documentation

How It Works
------------
1. Get categories Extracts category links from the sidebar.
2. Loop through categories Visits each category page.
3. Scrape books Collects book details from every page in the category.
4. Handle pagination Follows next links until no more pages exist.
5. Save results Flattens all data and writes to books.csv.
