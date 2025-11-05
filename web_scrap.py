import time
import re
import csv
import os
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.common.exceptions import TimeoutException, WebDriverException
from bs4 import BeautifulSoup
import requests

CHROME_DRIVER_PATH = None 
HEADLESS_MODE = False
SELENIUM_TIMEOUT = 15
CSV_DIR = "movie_data"

def setup_driver():
    options = Options()
    if HEADLESS_MODE:
        options.add_argument("--headless=new")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--start-maximized")
    options.add_argument("user-agent=Mozilla/5.0")

    try:
        if CHROME_DRIVER_PATH:
            service = Service(executable_path=CHROME_DRIVER_PATH)
            driver = webdriver.Chrome(service=service, options=options)
        else:
            driver = webdriver.Chrome(options=options)
        return driver
    except WebDriverException as e:
        print(f"❌ Error setting up WebDriver: {e}")
        return None

def ensure_csv_directory():
    if not os.path.exists(CSV_DIR):
        os.makedirs(CSV_DIR)
        print(f"📁 Created directory: {CSV_DIR}")

def save_top_movies_to_csv(movies):
    ensure_csv_directory()
    filename = os.path.join(CSV_DIR, "imdb_top250.csv")
    with open(filename, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["rank", "title", "year", "rating", "url"])
        writer.writeheader()
        writer.writerows(movies)
    print(f"✅ Saved {len(movies)} movies to {filename}")
    return filename

def get_top_250_movies():
    driver = setup_driver()
    if not driver:
        return []

    try:
        print("🎬 Fetching IMDb Top 250 movies...")
        driver.get("https://www.imdb.com/chart/top/")

        # ✅ Wait longer & scroll to load dynamic content
        time.sleep(6)
        driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
        time.sleep(4)

        soup = BeautifulSoup(driver.page_source, "html.parser")

        movies = []
        items = soup.select("li.ipc-metadata-list-summary-item")

        for i, item in enumerate(items, start=1):
            title_el = item.select_one("h3.ipc-title__text")
            link_el = item.select_one("a[href*='/title/']")
            year_el = item.select_one("span.cli-title-metadata-item")
            rating_el = item.select_one("span.ipc-rating-star")

            if title_el and link_el:
                title_text = title_el.get_text(strip=True)
                link = "https://www.imdb.com" + link_el["href"].split("?")[0]
                year = year_el.get_text(strip=True) if year_el else "N/A"
                rating = rating_el.get_text(strip=True) if rating_el else "N/A"

                movies.append({
                    "rank": i,
                    "title": title_text,
                    "year": year,
                    "rating": rating,
                    "url": link
                })

        if movies:
            save_top_movies_to_csv(movies)
            print(f"🎉 Successfully fetched {len(movies)} movies.")
        else:
            print("❌ No movies found — IMDb layout might’ve changed again.")
        return movies

    except Exception as e:
        print(f"⚠️ Error fetching movies: {e}")
        return []
    finally:
        driver.quit()

# ---- helper: fetch summaries (optional, same as before) ----
def get_movie_details(url):
    try:
        headers = {'User-Agent': 'Mozilla/5.0'}
        r = requests.get(url, headers=headers, timeout=10)
        r.raise_for_status()
        soup = BeautifulSoup(r.text, "html.parser")
        title = soup.find("h1")
        plot = soup.find("span", {"data-testid": "plot-l"})
        return {
            "Movie Name": title.text.strip() if title else "N/A",
            "Summary": plot.text.strip() if plot else "N/A"
        }
    except Exception as e:
        print(f"Error fetching details: {e}")
        return {"Movie Name": "N/A", "Summary": "N/A"}

# ---- main ----
def main():
    top_movies = get_top_250_movies()
    if not top_movies:
        print("❌ Couldn’t fetch any movies.")
        return

    while True:
        query = input("\n🎥 Enter movie name (or 'exit'): ").strip()
        if query.lower() == "exit":
            break
        found = [m for m in top_movies if query.lower() in m["title"].lower()]
        if found:
            print(f"✅ Found: {found[0]['title']}\n🔗 {found[0]['url']}")
        else:
            print("❌ Movie not found in Top 250 list.")

if __name__ == "__main__":
    main()
