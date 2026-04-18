import dataclasses
import sys
import os
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.fetcher import fetch_all_company_news
from utils.parser import extract_signals
from utils.models import SignalResult

# Only accept news from the last 30 days
MAX_DAYS_OLD = 30


def detect_mass_hiring(company, max_days = MAX_DAYS_OLD):
    news_items = fetch_all_company_news(company)
    best_signal = None
    highest_score = 0

    now_utc = datetime.now(timezone.utc)

    for item in news_items:
        pub_date_str = item.get('published_at', '')

        if pub_date_str:
            try:
                article_date = parsedate_to_datetime(pub_date_str)
                if article_date.tzinfo is None:
                    article_date = article_date.replace(tzinfo=timezone.utc)

                days_old = (now_utc - article_date).days

                if days_old > max_days:
                    continue

            except Exception:
                pass

        #  2. Parse the Text 
        parsed_data = extract_signals(item['title'])
        keywords = parsed_data['keywords']
        has_numeric = parsed_data['has_numeric_signal']
        is_negative = parsed_data.get('is_negative', False)

        if is_negative or (not keywords and not has_numeric):
            continue

        #  3. Calculate Confidence Score 
        score = 0
        if has_numeric: score += 40
        for kw in keywords:
            if kw == "campus drive":
                score += 50
            elif kw in ["expansion", "scale up", "engineering hiring"]:
                score += 30
            elif kw in ["hiring", "hire"]:
                score += 20

        score = min(score, 100)

        #  4. Save the Best Signal 
        if score > highest_score:
            highest_score = score
            best_signal = SignalResult(
                company=company,
                signal_type="mass_hiring",
                source_url=item['link'],
                matched_keywords=keywords,
                signal_score=score,
                detected_at=now_utc.isoformat().replace("+00:00", "Z"),
                reason=f"Mass hiring activity detected (Confidence Score: {score}%) based on verified scale-up patterns."
            )

    return best_signal


if __name__ == "__main__":
    test_company = "Infosys"
    print(f"Scanning for {test_company} hiring signals (Max {MAX_DAYS_OLD} days old)...\n")
    result = detect_mass_hiring(test_company)

    if result:
        import json
        print(json.dumps(dataclasses.asdict(result), indent=4))
    else:
        print(f"No recent, strong hiring signals found for {test_company}.")
