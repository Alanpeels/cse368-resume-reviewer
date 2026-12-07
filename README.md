# Resume Reviewer

A local web application built with Flask, HTML, CSS, and vanilla JavaScript that evaluates resumes against job descriptions and suggests targeted section improvements using a local Ollama model (`llama3.2:3b`).

## Features

- **Resume & Job Description Input**: Paste text directly or upload `.pdf` and `.txt` files.
- **Resume Analysis**: Displays an estimated match score (0–100) with a progress bar, overall assessment, matching skills, missing qualifications, relevant experience, recommendations, and suggested keywords.
- **Resume Improvement Assistant**: Rewrites a selected resume section (`Professional Summary`, `Work Experience`, `Projects`, `Technical Skills`, or `Education`) to better align with the job description while preserving analysis results.
- **Local AI Privacy**: Sends prompts exclusively to your local Ollama server at `http://localhost:11434/api/generate`.

## Prerequisites

1. Python 3.10+
2. [Ollama](https://ollama.com/) installed and running locally with the Llama 3.2 3B model:
   ```bash
   ollama pull llama3.2:3b
   ollama serve
   ```

## Setup and Running

1. Create and activate a virtual environment (optional, recommended):
   ```bash
   python -m venv venv
   # Windows
   venv\Scripts\activate
   # macOS / Linux
   source venv/bin/activate
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Start the application:
   ```bash
   python app.py
   ```

4. Open `http://127.0.0.1:5000` in your browser.

## Project Structure

- `app.py` — Flask server, PDF/TXT extraction, prompt generation, and Ollama integration
- `templates/index.html` — Page structure
- `static/style.css` — Styling and responsive layout
- `static/script.js` — Client-side file upload handling, API requests, and DOM rendering
- `requirements.txt` — Python dependencies
- `.gitignore` — Git ignore rules
