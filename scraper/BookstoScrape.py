# %%
from bs4 import BeautifulSoup
import requests
import requests_cache
import csv
import urllib
import json
import pandas as pd

# %%
base_url = "https://books.toscrape.com/"

#Scrapes the book details from its page and return the details in the form of a dictionary(3)
def scrape_details_from_book_url(book_url):
    response = requests.get(book_url)
    soup = BeautifulSoup(response.content, "html.parser")

    product_page = soup.find("article", class_="product_page")

    name = product_page.find("div", class_="product_main").find("h1").text.strip()
    price = product_page.find("div", class_="product_main").find("p", class_="price_color").text.strip()
    stock = product_page.find("div", class_="product_main").find("p", class_="availability").text.strip()
    stars = product_page.find("p", class_="star-rating")["class"][1]
    description_header = product_page.find("div", id="product_description")
    if description_header:
        desc = description_header.find_next_sibling("p").text.strip()
    else:
        desc = "No description"
        
    return {
        "Name" : name,
        "Price" : price,
        "Stock" : stock,
        "Stars" : stars,
        "Description" : desc
    }
    
#Join Urls
def join_urls(base_url, relative_url):
    return urllib.parse.urljoin(base_url, relative_url)

#Give a url for a category and it will extract all links to book pages from it(2)
def get_all_book_abs_urls_from_category(category_url, root_url):
    response = requests.get(category_url)
    soup = BeautifulSoup(response.content, "html.parser")
    book_url_tags = soup.select("ol.row article.product_pod div.image_container a")
    book_rel_urls = [book_url_tag["href"] for book_url_tag in book_url_tags]
    book_abs_urls = [join_urls(root_url, book_rel_url) for book_rel_url in book_rel_urls]
    book_abs_urls_cor = [add_catalogue(book_abs_url) for book_abs_url in book_abs_urls]
    return book_abs_urls_cor

def add_catalogue(book_url):
     mid = book_url.split("/")
     mid.insert(3, "catalogue")
     return "/".join(mid)

#Gives absolute category urls as a list(1)
def get_absolute_category_urls(root_url):
    page = requests.get(root_url)
    soup = BeautifulSoup(page.content, "html.parser")
    category_url_tags = soup.select("div.side_categories ul.nav-list li ul li a")
    category_rel_urls = [category_tag["href"] for category_tag in category_url_tags]
    category_abs_urls = [join_urls(root_url, category_rel_url) for category_rel_url in category_rel_urls]
    return category_abs_urls


def pagination(category_url, root_url, info):
    page_num = 2
    page = "page-"+str(page_num)+".html"
    while True:
        page = "page-"+str(page_num)+".html"
        url = category_url.split("/")
        url[7] = page
        url = "/".join(url)

        response = requests.get(url)
        if response.status_code == 404:
            print("No more pages")
            break
        else:
            print(f"--Scraping Page {page_num}")
            books = get_all_book_abs_urls_from_category(url, root_url)
            book_num = 1
            for book in books:
                print(f"---Scraping book: {book_num}/{len(books)}")
                details = scrape_details_from_book_url(book)
                info.append(details)
                book_num += 1
                
            page_num += 1
#Gets category names form category URLs
def get_category_name(category_url):
    return category_url.split("/")[-2].split("_")[0].title()

# %%
categories = get_absolute_category_urls(base_url)
all_info = []
print("Total Categories:", len(categories))
cat_num = 1
requests_cache.install_cache("cache_ht", expire_after=3600)

for category in categories:
    category_name = get_category_name(category)
    print("-" * 50)
    print(f"Scraping Category: {cat_num}/{len(categories)}")
    books = get_all_book_abs_urls_from_category(category, base_url)
    
    category_info = []
    book_num = 1
    for book in books:
        print(f"---Scraping book: {book_num}/{len(books)}")
        details = scrape_details_from_book_url(book)
        details["Category"] = category_name
        category_info.append(details)
        book_num += 1
        
    pagination(category, base_url, category_info)
    all_info.append(category_info)
    cat_num += 1

# %%
#Export to csv
flat_info = [item for sublist in all_info for item in sublist]
with open("books_improved.csv", "w", newline="", encoding="utf-8") as f:
	fieldnames = ["Name", "Price", "Stock", "Stars", "Description"]
	writer = csv.DictWriter(f, fieldnames = fieldnames)
	writer.writeheader()
	writer.writerows(flat_info)

# %%
#Export to json
with open("books_improved.json", "w", encoding="utf-8") as f:
	json.dump(all_info, f, indent=4)

# %%
#Export to Excel
df = pd.DataFrame(flat_info)
df.to_excel("books_improved.xlsx", index=False)