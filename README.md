# Trend Analysis & Creative Intelligence Lab

A comprehensive Research & Development monorepo dedicated to **AI-driven fashion intelligence**. This repository houses a suite of five distinct engines and libraries designed to automate the entire creative lifecycle: from deep semantic trend research and web scraping to high-fidelity generative asset production.

## 📂 Repository Structure

This monorepo is organized into specialized independent projects:

```text
Trend Analysis/
│
├── creative-catalyst-engine/   # [Docker/FastAPI] The production-grade "Idea-to-Image" backend.
├── creative-catalyst-client/   # [Python SDK] The official API client for the Catalyst Engine.
│
├── ai-trend-reporter/          # [Research] Deep-dive trend analysis with Semantic Caching.
├── ai-trend-scrapper/          # [Curation] Scrapes and curates *real* images from the web.
├── fashion-trend-scrapper/     # [Generative] Scrapes text to *generate* synthetic images.
│
└── README.md                   # System Overview

```

---

## 🔬 Project Ecosystem

### 1. The Creative Catalyst Ecosystem

**Status:** Production-Ready | **Tech:** FastAPI, Docker, Redis, ChromaDB, ARQ

* **`creative-catalyst-engine`**: A robust, containerized web service that transforms creative briefs into multi-format fashion intelligence packages (reports + style guides + images).
* **Architecture:** Built on FastAPI and ARQ (Async-Redis-Queue) for true asynchronous processing.
* **Smart Caching:** Features a multi-level cache (L0 Intent Cache & L1 Semantic Cache) to prevent redundant AI inference.
* **Creative Antagonist:** Uses an internal AI agent to synthesize "surprising" design details to avoid generic outputs.

* **`creative-catalyst-client`**: The Python SDK for interacting with the Engine.
* **Real-Time:** Uses Server-Sent Events (SSE) to stream progress updates instead of polling.
* **Variation Workflow:** Supports "Conceptual Variation" (new ideas) and "Visual Variation" (new images via temperature adjustments).

### 2. Research & Intelligence

**Status:** Advanced R&D | **Tech:** Python, Gemini, ChromaDB

* **`ai-trend-reporter`**: An AI engine for automated concept development and research.
* **Self-Correcting AI:** If the JSON output fails validation, the system feeds the error back to the AI to fix itself automatically.
* **Semantic Caching:** Uses ChromaDB to find conceptually related past reports, returning cached results in <2 seconds.
* **Output:** Generates a "Brain" (itemized trend report) and an "Art Director's Shot List" (image prompts).

### 3. Scrapers & Visual Curation

**Status:** Functional Tools | **Tech:** Playwright, Google Search API

* **`ai-trend-scrapper`** (The Curator): Focuses on finding **existing** imagery.
* **Workflow:** Generates search queries -> Scrapes live websites -> Uses an AI "Art Director" to filter the scraped images for quality.
* **Resilience:** Uses Playwright to handle JavaScript-heavy sites that block simple scrapers.

* **`fashion-trend-scrapper`** (The Generator): Focuses on creating **new** imagery.
* **Workflow:** Scrapes text articles for context -> Synthesizes findings -> Generates a *new* editorial photograph using the ModelsLab API.
* **Configuration:** Allows easy customization of the prompt template (e.g., "Vintage 1970s film style").

---

## 🚀 Getting Started

Each project runs independently. Please refer to the `README.md` inside each sub-directory for specific installation instructions.

### Quick Links

* **To run the production backend:** [Go to creative-catalyst-engine](https://www.google.com/search?q=./creative-catalyst-engine)
* **To generate a deep research report:** [Go to ai-trend-reporter](https://www.google.com/search?q=./ai-trend-reporter)
* **To curate real-world images:** [Go to ai-trend-scrapper](https://www.google.com/search?q=./ai-trend-scrapper)

## 🛠️ Common Prerequisites

Most projects in this lab require the following environment secrets. It is recommended to keep these handy:

1. **Google Gemini API Key** (for intelligence & summarization).
2. **Google Custom Search API Key & Engine ID** (for web discovery).
3. **Playwright Browsers** (for the scraping engines).

## 🤝 License

This monorepo contains multiple projects. Please check the `LICENSE` file in each individual subdirectory for specific licensing terms. Generally, the tools are licensed under MIT.
