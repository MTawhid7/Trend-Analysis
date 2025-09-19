# Definitive Workflow Guide for `creative-catalyst-client`

Welcome to the official development workflow for the Creative Catalyst API Client. This guide is the single source of truth for how we develop, test, and publish new versions of this package.

---

## Table of Contents

- [Definitive Workflow Guide for `creative-catalyst-client`](#definitive-workflow-guide-for-creative-catalyst-client)
  - [Table of Contents](#table-of-contents)
  - [1. Core Philosophy: The "Factory"](#1-core-philosophy-the-factory)
  - [2. One-Time Project Setup](#2-one-time-project-setup)
  - [3. The Day-to-Day Development Workflow](#3-the-day-to-day-development-workflow)
    - [Step 1: Making Code Changes](#step-1-making-code-changes)
    - [Step 2: Testing Your Changes](#step-2-testing-your-changes)
    - [Step 3: Managing Dependencies](#step-3-managing-dependencies)
  - [4. The Definitive Release Workflow](#4-the-definitive-release-workflow)
    - [Step 1: Finalize Code and Bump Version](#step-1-finalize-code-and-bump-version)
    - [Step 2: Build the Distributable Package](#step-2-build-the-distributable-package)
    - [Step 3: Commit the Version Bump](#step-3-commit-the-version-bump)
    - [Step 4: Create the Signed Git Tag](#step-4-create-the-signed-git-tag)
    - [Step 5: Push to Trigger Automated Publishing](#step-5-push-to-trigger-automated-publishing)
    - [Step 6: Verify the Publication](#step-6-verify-the-publication)
  - [5. Git Strategy](#5-git-strategy)

---

## 1. Core Philosophy: The "Factory"

It is critical to understand the relationship between our two main repositories:

-   **`CreativeCatalystEngine` (The R&D Lab):** This is where new features for the client are often prototyped and tested against a live server. The `api_client/` folder in this repository is a **local testing tool**, not the final product.
-   **`creative-catalyst-client` (This Project - The Factory):** This is the official, standalone project for the client package. Its sole purpose is to produce clean, versioned, and distributable releases of the client library.

**The Golden Rule:** Code is prototyped in the "Lab" but is only officially released from the "Factory." This workflow guide is for operating the Factory.

---

## 2. One-Time Project Setup

This is the process for a new developer to set up a local environment for working on the client package itself.

1.  **Clone the Repository:**
    ```bash
    git clone https://github.com/MTawhid7/creative-catalyst-client.git
    cd creative-catalyst-client
    ```
2.  **Create and Activate a Virtual Environment:**
    ```bash
    python3 -m venv venv
    source venv/bin/activate
    ```
3.  **Install All Dependencies:**
    This command installs the client in "editable" mode (`-e .`) along with all development tools like `pip-tools` and `pytest`.
    ```bash
    pip install -r dev-requirements.txt
    ```
4.  **Configure Your IDE:**
    Point your IDE (e.g., VS Code) to use the Python interpreter located at `./venv/bin/python`. This will enable correct linting and autocompletion.

---

## 3. The Day-to-Day Development Workflow

### Step 1: Making Code Changes

-   All source code for the library lives in the `src/api_client/` directory.
-   Make your changes here, following standard Python best practices.

### Step 2: Testing Your Changes

To test the client, you need a live server to talk to. This requires a two-project setup.

1.  **Start the Server:**
    *   In a separate terminal, navigate to your `CreativeCatalystEngine` project.
    *   Run `make up` to start the full application stack in Docker.

2.  **Run a Test Script:**
    *   To test your local changes to the client, you will need a simple test script. It is a best practice to create a temporary `run_test.py` file in the root of the `creative-catalyst-client` project for this purpose.

    **Example `run_test.py`:**
    ```python
    # run_test.py
    import os
    from src.api_client.client import CreativeCatalystClient

    # Point to your locally running server
    os.environ["CREATIVE_CATALYST_API_URL"] = "http://127.0.0.1:9500"

    client = CreativeCatalystClient()
    # ... your test logic here ...
    ```
    *   Run the script from your activated `venv`: `python run_test.py`.

### Step 3: Managing Dependencies

This project uses `pip-tools` for deterministic dependency management.

-   **To add a production dependency:** Add the package to the `dependencies` list in `pyproject.toml`.
-   **To add a development dependency:** Add the package to `dev-requirements.in`.
-   **After making changes, regenerate the lock files:**
    ```bash
    pip-compile --strip-extras dev-requirements.in
    pip install -r dev-requirements.txt
    ```

---

## 4. The Definitive Release Workflow

This is the formal process for publishing a new version of the client to PyPI.org.

### Step 1: Finalize Code and Bump Version

1.  Ensure all your code changes are complete, tested, and merged into the `main` branch.
2.  Open `pyproject.toml`.
3.  Increment the `version` number following [Semantic Versioning](https://semver.org/):
    *   **MAJOR** (e.g., `1.1.1` -> `2.0.0`): For breaking changes.
    *   **MINOR** (e.g., `1.1.1` -> `1.2.0`): For new, backward-compatible features.
    *   **PATCH** (e.g., `1.1.1` -> `1.1.2`): For backward-compatible bug fixes.

### Step 2: Build the Distributable Package

This step ensures your package is valid and creates the files for publication.

1.  Clean any old build artifacts:
    ```bash
    rm -rf dist/
    ```
2.  Run the build command:
    ```bash
    python -m build
    ```

### Step 3: Commit the Version Bump

Create a dedicated commit for the release.

1.  Stage all changes (including the updated `pyproject.toml`):
    ```bash
    git add .
    ```
2.  Commit with a conventional message:
    ```bash
    git commit -m "chore: Release version 2.0.0"
    ```

### Step 4: Create the Signed Git Tag

The tag is the permanent marker for this release in our history.

1.  Run the signed tag command. This will open your text editor.
    ```bash
    git tag -s v2.0.0
    ```
2.  Write a high-quality, multi-line release note summarizing the changes, then save and close the editor.

### Step 5: Push to Trigger Automated Publishing

We use a two-step push to ensure the GitHub Actions workflow triggers reliably.

1.  **Push the commit first:** This ensures the `main` branch on GitHub is fully up-to-date.
    ```bash
    git push origin main
    ```
2.  **Push the tag separately:** This is the event that will trigger the publishing workflow.
    ```bash
    git push origin v2.0.0
    ```

### Step 6: Verify the Publication

1.  Go to the **"Actions"** tab of the repository on GitHub and confirm the workflow run completes with a green checkmark.
2.  Go to the project's page on **PyPI.org** and confirm the new version is live.

---

## 5. Git Strategy

-   **Main Branch:** The `main` branch is the single source of truth for the latest stable, released code.
-   **Feature Branches:** All new work must be done on short-lived feature branches (e.g., `feat/add-new-exception`).
-   **Pull Requests:** Changes are merged into `main` via Pull Requests, which require at least one code review.
-   **Releases:** Releases are created by tagging a specific commit on the `main` branch.
