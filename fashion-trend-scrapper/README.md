Of course. Here is a shorter, well-structured README that keeps the essential information and is formatted in Markdown.

---

# Fashion Trend Visualization Engine

This autonomous pipeline dynamically discovers current fashion trend articles using the **Google Search API**, scrapes content with **Playwright**, synthesizes the findings, and generates a high-quality editorial photograph with the **ModelsLab API**.

An optional **Google Gemini** integration can be enabled for more advanced, AI-powered data extraction.

### Core Workflow

The project follows a linear, five-stage pipeline orchestrated by `main.py`:

`[ Search Query ]` -> `[ Discovery ]` -> `[ Scraping ]` -> `[ Extraction ]` -> `[ Prompting ]` -> `[ Image Generation ]` -> `[ Final Image ]`

---

## Quickstart

#### 1. Setup Environment

```bash
# Clone the repository
git clone https://github.com/your-username/fashion-trend-engine.git
cd fashion-trend-engine

# Create and activate a virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Install Playwright's browser binaries
python -m playwright install
```

#### 2. Configure API Keys

Create a `.env` file in the project root and add your API keys.

```ini
# .env file template

# REQUIRED: For image generation (https://modelslab.com/)
MODELSLAB_API_KEY="your_modelslab_api_key_here"

# REQUIRED: For website discovery (Google Cloud Console)
GOOGLE_SEARCH_API_KEY="your_google_search_api_key_here"
SEARCH_ENGINE_ID="your_programmable_search_engine_id_here"

# OPTIONAL: For advanced AI extraction (https://makersuite.google.com/)
GOOGLE_API_KEY="your_google_gemini_api_key_here"
```

#### 3. Run the Pipeline

```bash
python main.py
```
The final image will be saved in the `outputs/images/` directory.

---

## Customization

#### Changing the Search Query

To find different trends, edit the `search_query` variable in **`main.py`**:
```python
# in main.py
...
    search_query = "90s grunge revival fashion articles"
...
```

#### Changing the Image Style

To alter the mood of the generated image, edit the `PROMPT_TEMPLATE` variable in **`config.py`**:
```python
# in config.py
...
PROMPT_TEMPLATE = (
    "Vintage 1970s film photograph of a model... "
    "Atmosphere should be grainy, warm tones, natural sunlight..."
)
...
```

---

## Project Structure

-   `main.py`: Orchestrates the entire pipeline.
-   `discover.py`: Finds relevant websites using the Google Search API.
-   `scraper.py`: Scrapes text content from URLs.
-   `extractor.py`: Extracts structured data from text.
-   `prompt_builder.py`: Builds the final creative prompt.
-   `image_client.py`: Handles communication with the ModelsLab API.
-   `config.py`: Central configuration for API keys, paths, and templates.
-   `logger.py`: Sets up application-wide logging.
-   `requirements.txt`: Project dependencies.
-   `.gitignore`: Specifies files for Git to ignore.