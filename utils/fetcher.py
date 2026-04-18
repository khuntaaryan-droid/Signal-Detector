import requests
import xml.etree.ElementTree as ET
import time
from urllib.parse import quote


def resilient_get(url, headers, max_retries=3):
    """
    Attempts to fetch a URL. If it fails, it waits and tries again,
    doubling the wait time after each failure (Exponential Backoff).
    """
    for attempt in range(max_retries):
        try:
            response = requests.get(url, headers=headers, timeout=10)
            response.raise_for_status()
            return response
        except requests.exceptions.RequestException as e:
            if attempt == max_retries - 1:
                print(f"      [Network Error] Failed to fetch data after {max_retries} attempts. Giving up.")
                return None
            wait_time = 2 ** (attempt + 1)
            print(f"      [Network Warning] Connection issue. Retrying in {wait_time} seconds... ({e})")
            time.sleep(wait_time)
    return None


def fetch_google_news(company_name):
    query = quote(f'allintitle:"{company_name}" AND ("hiring" OR "expansion" OR "jobs")')
    url = f"https://news.google.com/rss/search?q={query}"

    headers = {"User-Agent": "Mozilla/5.0"}
    articles = []

    # Use our new resilient fetcher instead of standard requests.get()
    response = resilient_get(url, headers=headers)

    if not response:
        return articles  # Return empty list if the fetch completely failed

    try:
        root = ET.fromstring(response.content)

        for item in root.findall('.//item'):
            title = item.find('title').text if item.find('title') is not None else ""
            link = item.find('link').text if item.find('link') is not None else ""
            pub_date = item.find('pubDate').text if item.find('pubDate') is not None else ""

            articles.append({
                "title": title,
                "link": link,
                "published_at": pub_date,
                "source": "Google News"
            })

    except Exception as e:
        print(f"      [XML Parse Error] Failed to parse Google News for {company_name}: {e}")

    return articles


def fetch_reddit_news(company_name):
    query = quote(company_name)
    url = f"https://www.reddit.com/search.json?q={query}&sort=relevance&limit=10"

    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120.0.0.0"
    }

    articles = []

    # Use our new resilient fetcher
    response = resilient_get(url, headers=headers)

    if not response:
        return articles

    try:
        data = response.json()

        if 'data' in data and 'children' in data['data']:
            posts = data['data']['children']
            for post in posts:
                post_data = post.get('data', {})
                title = post_data.get('title', '')
                permalink = post_data.get('permalink', '')

                articles.append({
                    "title": title,
                    "link": f"https://www.reddit.com{permalink}",
                    "source": "Reddit"
                })

    except Exception as e:
        print(f"      [Reddit Parse Error] {e}")

    return articles


def fetch_all_company_news(company_name):
    """
    Calls all available sources and combines the results.
    """
    all_articles = []
    all_articles.extend(fetch_google_news(company_name))
    all_articles.extend(fetch_reddit_news(company_name))
    return all_articles


if __name__ == "__main__":
    sample_company = "Amazon"
    print(f"Fetching multi-source news for {sample_company}...\n")

    news_items = fetch_all_company_news(sample_company)

    for i, item in enumerate(news_items[:10]):  # Print the first 5 results
        print(f"{i + 1}. [{item['source']}] {item['title']}")
        print(f"   Link: {item['link']}\n")
