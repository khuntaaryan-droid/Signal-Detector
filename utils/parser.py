import re
from nltk.stem import PorterStemmer

# Initialize the Porter Stemmer
stemmer = PorterStemmer()

# We define the ROOT forms of the keywords we want to find
# e.g., 'hire' covers hiring, hired, hires
# e.g., 'expand' covers expansion, expanded, expands
TARGET_STEMS = {
    stemmer.stem("hiring"),
    stemmer.stem("expansion"),
    stemmer.stem("scale"),
    stemmer.stem("engineering"),
    stemmer.stem("campus")
}

NEGATIVE_STEMS = {
    stemmer.stem("resign"),
    stemmer.stem("layoff"),
    stemmer.stem("scam"),
    stemmer.stem("quit"),
    stemmer.stem("fired")
}


def extract_signals(text: str):
    if not text:
        return {"keywords": [], "has_numeric_signal": False, "is_negative": False}

    text_lower = text.lower()

    # Clean the text: remove punctuation and split into individual words
    words = re.findall(r'\b\w+\b', text_lower)

    # Stem every word found in the article title
    # Example: "Hired" becomes "hire", "Expansion" becomes "expand"
    stemmed_words = [stemmer.stem(w) for w in words]

    # 1. Check for Negative Signals using Stems
    for s in stemmed_words:
        if s in NEGATIVE_STEMS:
            return {"keywords": [], "has_numeric_signal": False, "is_negative": True}

    # 2. Check for Positive Keywords using Stems
    matched_stems = []
    for s in stemmed_words:
        if s in TARGET_STEMS:
            matched_stems.append(s)

    # 3. Proximity Numeric Detection (as we discussed earlier)
    # This regex catches numbers close to hiring-related words
    numeric_pattern = r'(\d[\d,]*\+?).{0,30}?(hires|engineers|jobs|roles|positions)'
    numeric_matches = re.findall(numeric_pattern, text_lower)

    return {
        "keywords": list(set(matched_stems)),  # Unique stems found
        "has_numeric_signal": bool(numeric_matches),
        "is_negative": False,
        "raw_matches": numeric_matches
    }


if __name__ == "__main__":
    sample_text = "Infosys announces massive expansion, planning 500+ hires for new campus drive."
    print(f"Analyzing snippet: '{sample_text}'\n")

    results = extract_signals(sample_text)

    print(f"Matched Keywords: {results['keywords']}")
    print(f"Has Numeric Signal: {results['has_numeric_signal']}")
