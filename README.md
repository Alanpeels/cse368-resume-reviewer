# Resume Reviewer

A local Streamlit web application that analyzes resumes against job descriptions and suggests targeted section improvements using a local Ollama model (`llama3.2:3b`).

## Features

- **Resume & Job Description Input**: Upload `.pdf` or `.txt` files or paste text directly.
- **Resume Analysis**: Displays an estimated match score (0–100) with a progress bar, overall assessment, matching skills, missing qualifications, relevant experience, recommendations, and suggested keywords.
- **Resume Improvement Assistant**: Rewrites a selected resume section (`Professional Summary`, `Work Experience`, `Projects`, `Technical Skills`, or `Education`) to better match the job description while preserving your analysis results.
- **Local AI**: Sends prompts to your local Ollama server at `http://localhost:11434/api/generate`.

## Prerequisites

1. Python 3.10+
2. [Ollama](https://ollama.com/) installed and running locally with the Llama 3.2 3B model:
   ```bash
   ollama pull llama3.2:3b
   ollama serve
   ```

## Setup and Running

1. Activate the virtual environment:
   ```powershell
   venv\Scripts\activate
   ```

2. Install dependencies (if needed):
   ```powershell
   pip install -r requirements.txt
   ```

3. Run the Streamlit app:
   ```powershell
   streamlit run app.py
   ```
