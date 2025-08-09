# Fashion Trend Image Generator

This modular Python project automates the creation of fashion imagery by:
1.  Scraping top fashion trend websites using Playwright.
2.  Extracting structured trend data (colors, fabrics, silhouettes) using a robust keyword-based approach.
3.  Offering an optional, modular hook for advanced AI-powered extraction using **Google Gemini**.
4.  Building a detailed, high-quality prompt from the extracted data using a curated template.
5.  Calling the **ModelsLab API (Stable Diffusion)** to generate an image and save it locally.

## Project Structure

-   `main.py`: The main entrypoint that orchestrates the entire pipeline.
-   `config.py`: Centralized configuration for API keys, directories, URLs, and constants.
-   `logger.py`: Standardized logging setup for console and file output.
-   `scraper.py`: Contains the `TrendScraper` class for fetching article content.
-   `extractor.py`: Contains the `TrendExtractor` class for parsing text and extracting structured data.
-   `prompt_builder.py`: Contains the `PromptBuilder` class for creating the final image prompt.
-   `image_client.py`: A client class to handle all interactions with the **ModelsLab API**.
-   `requirements.txt`: A list of all Python dependencies for the project.

## Setup Instructions

1.  **Create and activate a virtual environment:**
    ```bash
    python -m venv venv
    source venv/bin/activate
    # On Windows, use: venv\Scripts\activate
    ```

2.  **Install dependencies:**
    ```bash
    pip install -r requirements.txt
    ```

3.  **Install Playwright browser binaries:**
    ```bash
    python -m playwright install
    ```

4.  **Set up environment variables:**
    Create a file named `.env` in the root of your project directory. Add your API keys:
    *   Get your **ModelsLab key** from [modelslab.com](https://modelslab.com/).
    *   **(Optional)** Get your **Google AI Studio key** from [makersuite.google.com](https://makersuite.google.com/) for enhanced data extraction.

    Your `.env` file should look like this:
    ```
    MODELSLAB_API_KEY="your_modelslab_api_key_here"
    GOOGLE_API_KEY="your_google_api_key_here"
    ```
    The application will automatically load these keys.

## How to Run

Execute the main pipeline from your terminal:
```bash
python main.py