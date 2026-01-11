# %%
from bs4 import BeautifulSoup
import requests
import requests_cache
import csv
import urllib
import json
import pandas as pd
import time

# %%
base_url = "https://books.toscrape.com/"
requests_cache.install_cache("cache_ht", expire_after=3600)

# Helper function to make requests with retries and timeout
def safe_get(url, retries=3, timeout=10, delay=2):
    for attempt in range(1, retries + 1):
        try:
            response = requests.get(url, timeout=timeout)
            response.raise_for_status()
            return response
        except (requests.exceptions.RequestException, requests.exceptions.ReadTimeout) as e:
            print(f"Attempt {attempt} failed for {url}: {e}")
            if attempt == retries:
                print("Giving up.")
                return None
            time.sleep(delay)

# %%
def scrape_details_from_book_url(book_url):
    response = safe_get(book_url)
    if not response:
        return {
            "Name": "N/A",
            "Price": "N/A",
            "Stock": "N/A",
            "Stars": "N/A",
            "Description": "N/A"
        }

    soup = BeautifulSoup(response.content, "html.parser")
    product_page = soup.find("article", class_="product_page")

    name = product_page.find("div", class_="product_main").find("h1").text.strip()
    price = product_page.find("div", class_="product_main").find("p", class_="price_color").text.strip()
    stock = product_page.find("div", class_="product_main").find("p", class_="availability").text.strip()
    stars = product_page.find("p", class_="star-rating")["class"][1]
    description_header = product_page.find("div", id="product_description")
    desc = description_header.find_next_sibling("p").text.strip() if description_header else "No description"
    
    return {
        "Name": name,
        "Price": price,
        "Stock": stock,
        "Stars": stars,
        "Description": desc
    }

def join_urls(base_url, relative_url):
    return urllib.parse.urljoin(base_url, relative_url)

def add_catalogue(book_url):
    mid = book_url.split("/")
    mid.insert(3, "catalogue")
    return "/".join(mid)

def get_all_book_abs_urls_from_category(category_url, root_url):
    response = safe_get(category_url)
    if not response:
        return []

    soup = BeautifulSoup(response.content, "html.parser")
    book_url_tags = soup.select("ol.row article.product_pod div.image_container a")
    book_rel_urls = [tag["href"] for tag in book_url_tags]
    book_abs_urls = [join_urls(root_url, rel) for rel in book_rel_urls]
    return [add_catalogue(url) for url in book_abs_urls]

def get_absolute_category_urls(root_url):
    response = safe_get(root_url)
    if not response:
        return []

    soup = BeautifulSoup(response.content, "html.parser")
    category_tags = soup.select("div.side_categories ul.nav-list li ul li a")
    category_rel_urls = [tag["href"] for tag in category_tags]
    return [join_urls(root_url, rel) for rel in category_rel_urls]

def pagination(category_url, root_url, info):
    page_num = 2
    while True:
        page = f"page-{page_num}.html"
        url_parts = category_url.split("/")
        url_parts[7] = page
        url = "/".join(url_parts)

        response = safe_get(url)
        if not response or response.status_code == 404:
            print("No more pages")
            break

        print(f"--Scraping Page {page_num}")
        books = get_all_book_abs_urls_from_category(url, root_url)
        for i, book in enumerate(books, start=1):
            print(f"---Scraping book: {i}/{len(books)}")
            details = scrape_details_from_book_url(book)
            info.append(details)
        page_num += 1

def get_category_name(category_url):
    return category_url.split("/")[-2].split("_")[0].title()

# %%
categories = get_absolute_category_urls(base_url)
all_info = []
print("Total Categories:", len(categories))

for cat_num, category in enumerate(categories, start=1):
    print("-" * 50)
    print(f"Scraping Category: {cat_num}/{len(categories)}")
    category_name = get_category_name(category)

    books = get_all_book_abs_urls_from_category(category, base_url)
    category_info = []

    for book_num, book in enumerate(books, start=1):
        print(f"---Scraping book: {book_num}/{len(books)}")
        details = scrape_details_from_book_url(book)
        details["Category"] = category_name
        category_info.append(details)

    pagination(category, base_url, category_info)
    all_info.append(category_info)

# %%
flat_info = [item for sublist in all_info for item in sublist]

with open("books_improved.csv", "w", newline="", encoding="utf-8") as f:
    fieldnames = ["Name", "Price", "Stock", "Stars", "Description", "Category"]
    writer = csv.DictWriter(f, fieldnames=fieldnames)
    writer.writeheader()
    writer.writerows(flat_info)

# %%
with open("books_improved.json", "w", encoding="utf-8") as f:
    json.dump(all_info, f, indent=4)

# %%
df = pd.DataFrame(flat_info)
df.to_excel("books_improved.xlsx", index=False)
