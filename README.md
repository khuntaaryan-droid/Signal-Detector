# Signal Detector(Mass Hiring)

A local, serverless-style Python application designed to detect mass hiring and scale-up business signals for target companies using public data sources.
### ✨ Key Technical Features
* **Algorithmic NLP:** Utilizes NLTK Porter Stemming for robust linguistic matching.
* **No-AI Compliance:** 100% local, rule-based logic with zero reliance on LLMs or paid APIs.
* **Resilient Ingestion:** Custom network retry logic for robust RSS parsing.

## 🚀 Setup and Run Instructions

### Prerequisites
* Python 3.10+ installed on your machine.

### Project Structure
```markdown
signal-detector/
├── data/
│   ├── target_companies.json   # Input list
│   └── output.json             # Generated signals
├── signals/
│   └── mass_hiring.py          # Detection & Scoring module
├── utils/
│   ├── fetcher.py              # Google News RSS ingestion
│   └── parser.py               # Regex and keyword matching
├── main.py                     # CLI Orchestrator
├── requirements.txt            
└── README.md
```

### Installation
1. Clone or download this repository.
2. Open your terminal and navigate to the root directory of the project.
3. Create a virtual environment
   ```bash
   python -m venv .venv
4. Install the required dependencies:
   ```bash
   pip install -r requirements.txt

### Running the Application
1. Ensure your target companies are listed in `data/target_companies.json`.
2. Run the main orchestrator script:
   ```bash
   python main.py

#### Expected Input Format
Your `data/target_companies.json` should be a simple list of strings:
```json
[
  "Infosys",
  "TCS",
  "Wipro"
]
```
#### Expected Output Format
The resulting data/output.json will look like this:
```json
{
  "company": "Infosys",
  "signal_type": "mass_hiring",
  "source_url": "[https://news.google.com/](https://news.google.com/)...",
  "matched_keywords": ["hiring", "500+ hires"],
  "signal_score": 90,
  "detected_at": "2023-10-27T10:00:00Z",
  "reason": "Mass hiring activity detected based on keywords and numeric signals."
}
```
The script will output the results directly to the console and save a structured machine-readable JSON file at `data/output.json`

## 🧠 Design Explanation

### Data Ingestion Approach
To adhere to the constraints of using no paid APIs or external AI, the data ingestion module (`utils/fetcher.py`) utilizes the standard requests library to query Google News RSS feeds.
* The search query is dynamically constructed using URL-encoded target keywords (e.g., "Infosys hiring OR "new office" OR expansion").

* The raw XML response is parsed using Python's built-in `xml.etree.ElementTree` to extract the article title, link, and publication date.

### Scoring Logic
TThe signal detection and scoring logic (`signals/mass_hiring.py` and `utils/parser.py`) relies on rule-based Natural Language Processing (NLP) and Regular Expressions (Regex).

* **Linguistic Normalization (NLP):** Before scoring, the raw text is processed using the **Porter Stemmer algorithm** (via the `nltk` library). This mathematically reduces words to their base root (e.g., "hiring," "hired," and "hires" all become "hire"). This ensures high signal recall without the need for an LLM.
* **Keyword Matching:** The stemmed text is scanned for target phrases related to expansion, scaling, and campus drives.
* **Numeric Signals:** A proximity-based Regex pattern extracts numbers only when they appear near hiring indicators (e.g., "500+ hires", "1,000 engineers").
* **Confidence Score (0-100):** Points are assigned based on the strength of the matched signals. For example, a basic keyword stem adds 20 points, a strong intent keyword like "campus" adds 50 points, and detecting a numeric scale adds 40 points. The maximum score is capped at 100.

### Assumptions and Limitations
**Assumptions:** 
* **Data Consistency:** The solution assumes that the XML structure of the RSS feeds (Google News) remains consistent and publicly accessible without CAPTCHA blocking.
* **Language:** The current implementation of the Porter Stemmer algorithm assumes that the relevant business news is published in English.

**Limitations:** 
* **Semantic Nuance (No LLMs):** While algorithmic NLP (stemming) handles linguistic variations much better than raw Regex, it still lacks the deep semantic understanding of a Large Language Model. It may occasionally struggle with highly complex sentence structures, deep sarcasm, or double-negatives that a generative AI would catch.
* **Data Latency:** News aggregator RSS feeds inherently have a slight delay. A hiring announcement might appear on a company's actual Careers page 12-24 hours before it gets indexed and distributed through Google/Bing News feeds.
* **Algorithmic Over-stemming:** The Porter Stemmer is a mathematical heuristic, meaning there is a small chance of "over-stemming" (where two unrelated words are reduced to the same root), though the targeted nature of our keyword bank heavily mitigates this risk.
