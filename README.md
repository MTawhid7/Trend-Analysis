---

# Fashion Trends Generator using Gemini API

This project is a Python backend application that leverages the Google Gemini API to generate structured fashion trend reports. It takes a season and a year as input and produces a detailed, validated JSON object describing the latest fashion trends, including colors, fabrics, key pieces, and cultural drivers.

## Key Features

-   **Dynamic Trend Generation:** Generates unique fashion reports for any given season and year.
-   **Structured JSON Output:** Utilizes Gemini's JSON mode to ensure a reliable and machine-readable output.
-   **Data Validation:** Employs Pydantic for robust schema validation to guarantee the integrity of the generated data.
-   **Secure Configuration:** Manages the API key safely using a `.env` file.
-   **Robust Logging:** Includes comprehensive logging for easy debugging and monitoring of the application's lifecycle.
-   **Modular & Testable Design:** Built with a clean, decoupled architecture (service, client, extractor) that is easy to maintain and test.

## Technology Stack

-   Python 3.9+
-   Google GenAI for Python (`google-genai`)
-   Pydantic (for data validation)
-   Python Dotenv (`python-dotenv`)

## Project Structure

```
fashion_trends_backend/
│
├── .env                     # For storing secrets (API key)
├── .gitignore               # Specifies files for Git to ignore
├── pyproject.toml           # Project configuration for packaging
├── requirements.txt         # List of Python dependencies
│
├── fashion_trends/          # Main Python package
│   ├── __init__.py
│   ├── api_client.py        # Handles calls to the Gemini API
│   ├── config.py            # Loads configuration and constants
│   ├── extractor.py         # Parses and validates the API response
│   ├── logger.py            # Sets up logging for the application
│   ├── models.py            # Pydantic data models for schema definition
│   └── prompt_template.py   # The prompt template sent to the AI
│
└── scripts/
    └── fetch_trends.py      # The main runnable script
```

## Setup and Installation

Follow these steps to set up and run the project locally.

**1. Clone the Repository**
```bash
git clone <your-repository-url>
cd fashion_trends_backend
```

**2. Create and Activate a Virtual Environment**
It is highly recommended to use a virtual environment to manage project dependencies.
```bash
# Create the virtual environment
python -m venv venv

# Activate it (on macOS/Linux)
source venv/bin/activate

# Or activate it (on Windows)
.\venv\Scripts\activate
```

**3. Create the Environment File**
Create a file named `.env` in the root of the project directory. This file will hold your API key.
```
GEMINI_API_KEY="YOUR_ACTUAL_API_KEY_HERE"
```
**Important:** Your API key is a secret. The `.gitignore` file is already configured to prevent this file from being committed to Git.

**4. Install Dependencies**
Install all the necessary Python libraries from the `requirements.txt` file. Then, install the project itself in editable mode to make its modules available everywhere.
```bash
# Install required libraries
pip install -r requirements.txt

# Install the project package in editable mode
pip install -e .
```

## How to Run

To generate a new fashion trends report, run the `fetch_trends.py` script from the **project root directory**.

```bash
python scripts/fetch_trends.py
```

After the script successfully executes, you will find two new files in the root directory:
-   `fashion_trends.json`: A JSON file containing the generated trend report.
-   `fashion_trends_app.log`: A log file containing the full execution history, useful for debugging.

## How to Customize the Output

You can easily tweak the input to get different results from the AI.

#### 1. Change the Season and Year
This is the simplest method. Edit `scripts/fetch_trends.py` and change the arguments passed to the `get_fashion_trends` function.

```python
# In scripts/fetch_trends.py
# Change these values to get a different report
trend = get_fashion_trends("Autumn/Winter", 2026)
```

#### 2. Modify the Prompt Template
To get more creative or focused results, edit the instructions in `fashion_trends/prompt_template.py`.

-   **Change the AI's persona:**
    *From:* `You are a fashion trends research assistant.`
    *To:* `You are a head designer for a cutting-edge streetwear brand.`

-   **Add a specific theme or constraint:**
    *Add this line:* `Focus specifically on trends that blend 90s nostalgia with futuristic elements.`

#### 3. Adjust API Parameters
For more technical control over the AI's creativity, edit the `config` object in `fashion_trends/api_client.py`.

The most important parameter is `temperature`.
-   **Low temperature (e.g., `0.2`):** More predictable, focused, and deterministic output.
-   **High temperature (e.g., `0.9`):** More creative, random, and surprising output.

```python
# In fashion_trends/api_client.py
config=types.GenerateContentConfig(
    # ... other params
    temperature=0.8, # Increase for more creativity
)
```