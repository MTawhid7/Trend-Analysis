---

# AI Fashion Trend and Image Curation Pipeline

This project is a sophisticated, multi-stage Python application that leverages Generative AI to produce detailed fashion trend reports and automatically curate a selection of high-quality, relevant images.

It goes beyond simple text generation by creating an intelligent pipeline:
1.  **Generates** a structured trend report based on high-level creative direction (audience, region, theme).
2.  **Searches** the web using AI-generated queries to find real, existing articles for inspiration.
3.  **Scrapes** these live websites using browser automation to gather potential images.
4.  **Curates** the scraped images using a second AI call, acting as a "Chief Art Director" to select only the most relevant, high-quality visuals.

## Key Features

-   **Dynamic Creative Control:** Steer the trend generation by defining a target `audience`, `region`, `core_theme`, and `image_style_guide`.
-   **Intelligent Image Curation:** A multi-stage process finds and validates sources, scrapes images, and uses an AI "Art Director" to select the best visuals, filtering out ads and e-commerce shots.
-   **Robust Web Scraping:** Uses **Playwright** to automate a real browser, enabling it to scrape modern, JavaScript-heavy websites that would block simpler tools.
-   **AI-Generated Search Queries:** Solves the problem of AI "hallucination" by having the model generate search queries instead of fragile, non-existent URLs.
-   **Official Google Search Integration:** Uses the official Google Custom Search API to find real, relevant webpages, ensuring all scraped sources actually exist.
-   **Structured & Validated Data:** All text output is in a clean JSON format, validated by Pydantic models.
-   **Resilient & Modular:** Built with a decoupled architecture and robust error handling to manage timeouts and empty results without crashing.

## How It Works: The Data Pipeline

The application runs in two main phases, orchestrated by `scripts/fetch_trends.py`:

**Phase 1: Trend Report Generation**
1.  Takes creative inputs (audience, region, theme) from the user.
2.  Calls the Gemini API with a detailed prompt.
3.  The AI generates a comprehensive JSON object containing themes, colors, key pieces, and a list of *suggested Google search queries*.
4.  The JSON is validated with Pydantic and saved to `fashion_trends.json`.

**Phase 2: Image Curation**
1.  For each `search_query` from the report:
2.  The Google Custom Search API is called to find the top real webpage for that query.
3.  **Playwright** launches a browser, navigates to the validated URL, and scrapes the fully-rendered HTML to find all potential `<img>` tags.
4.  The list of scraped image URLs is sent to the Gemini API again with a highly specific "Art Director" prompt.
5.  The AI analyzes the list and returns a curated selection of the best 2-3 images that match the trend and style guide.
6.  The final, curated image URLs are saved to `trend_images.json`.

## Technology Stack

-   Python 3.9+
-   **Generative AI:** `google-genai` (Gemini 2.5 Flash)
-   **Web Scraping:** `playwright` (for browser automation) & `beautifulsoup4` (for HTML parsing)
-   **Web Search:** `google-api-python-client` (for official Google Custom Search API)
-   **Data Validation:** `pydantic`
-   **Configuration:** `python-dotenv`

## Project Structure

```
fashion_trends_backend/
│
├── .env
├── .gitignore
├── pyproject.toml
├── requirements.txt
│
├── fashion_trends/
│   ├── __init__.py
│   ├── api_client.py
│   ├── config.py
│   ├── extractor.py
│   ├── image_scout.py   # <-- Handles all Search & Scrape logic
│   ├── logger.py
│   ├── models.py
│   ├── prompt_template.py
│   └── service.py
│
└── scripts/
    └── fetch_trends.py      # <-- Main script & creative control panel
```

## Setup and Installation

**1. Clone the Repository**
```bash
git clone <your-repository-url>
cd fashion_trends_backend
```

**2. Create and Activate a Virtual Environment**
```bash
python -m venv venv
source venv/bin/activate  # On macOS/Linux
# .\venv\Scripts\activate  # On Windows
```

**3. Set Up Environment Variables**
Create a `.env` file in the project root. This project now requires **three** API keys.
```
# .env

# For Gemini API calls
GEMINI_API_KEY="your-gemini-api-key"

# For Google Custom Search API
GOOGLE_API_KEY="your-google-cloud-api-key"
SEARCH_ENGINE_ID="your-search-engine-id"
```

**4. Install Python Dependencies**
```bash
pip install -r requirements.txt
```

**5. Install Playwright Browsers (Crucial Step!)**
This is a one-time command that downloads the browser binaries Playwright needs to operate.
```bash
playwright install
```

**6. Install the Project Package**
This makes your `fashion_trends` modules available to the main script.
```bash
pip install -e .
```

## How to Run
All creative controls are located at the top of the `scripts/fetch_trends.py` file. First, edit the variables to define the trend you want, then run the script from the project root directory.

```bash
# 1. (Optional) Clear the previous log for a clean run
rm -f fashion_trends_app.log

# 2. Run the main application
python scripts/fetch_trends.py
```

## How to Customize (Your Control Panel)
Open `scripts/fetch_trends.py` and modify the variables in the "Creative Control Panel" section to generate different results.

```python
# In scripts/fetch_trends.py

# ...
# ======================================================================
#                     YOUR NEW CREATIVE CONTROL PANEL
# ======================================================================
# Set these variables to steer the trend generation.
target_audience = "High-net-worth fashion investors"
target_region = "New York City, USA"
target_core_theme = "Power dressing in modern silhouettes"

# Define the style of image you want for Phase 2.
target_image_style = "editorial fashion photography"
# ======================================================================
# ...
```

## Output Files

-   **`fashion_trends.json`**: Contains the detailed text report from Phase 1, including the theme, colors, key pieces, and the AI-generated search queries.
-   **`trend_images.json`**: Contains the final, curated list of direct image URLs from Phase 2, organized by the search query that found them.
-   **`fashion_trends_app.log`**: A detailed log of the entire pipeline's execution, useful for monitoring and debugging.