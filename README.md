# AI Interview Pro

AI Interview Pro analyzes a PDF resume, extracts key entities via SpaCy, and uses a generative model to produce tailored interview questions and model answers. It also includes a small utility to produce conceptual performance and extraction graphs.

## Features

- Analyze resumes (PDF) and extract Organizations, Locations, and Dates using SpaCy NER.
- Generate interview questions and model answers as structured JSON via a generative AI API.
- Simple Streamlit UI for uploading resumes and reviewing generated Q&A pairs.
- Utility to generate conceptual graphs demonstrating latency and NER extraction breakdown.

## Requirements

- Python 3.9+ recommended
- See `requirements.txt` for Python dependencies

## Environment

1. Create a `.env` file in the project root with your API key:

```
GOOGLE_API_KEY=your_api_key_here
```

2. The app uses SpaCy's small English model. Install it with:

```
python -m spacy download en_core_web_sm
```

## Install Dependencies

Install dependencies from `requirements.txt` (Windows PowerShell example):

```powershell
python -m pip install -r requirements.txt
```

If you prefer a virtual environment (recommended):

```powershell
python -m venv .venv; .\.venv\Scripts\Activate.ps1; python -m pip install -r requirements.txt
```

## Running the Streamlit App

Start the app (PowerShell):

```powershell
streamlit run main.py
```

Open the displayed local URL in your browser. Upload a PDF resume, wait for the NLP analysis to complete, then configure generation settings and generate Q&A pairs.

## Generating Graphs

The project contains `generate_graphs.py` which produces two conceptual PNG graphs in the project folder:

```powershell
python generate_graphs.py
```

This script is intended for demonstration and uses simulated/example data.

## Project Structure

- `main.py` — Streamlit web app and core workflow (resume parsing, SpaCy NER, AI generation).
- `generate_graphs.py` — Script to produce conceptual graphs (latency & NER extraction breakdown).
- `requirements.txt` — Project dependencies.
- `Results/` — Recommended output folder for any generated artifacts (graphs, exports).

## Troubleshooting

- Missing API key: ensure `GOOGLE_API_KEY` is set in `.env` and that the app can read environment variables.
- SpaCy model missing: run `python -m spacy download en_core_web_sm`.
- PDF parsing issues: `pdfplumber` extraction quality depends on the PDF content and encoding. If text appears empty, try a different PDF source or convert the PDF to a text-friendly version.
- Streamlit cached state: Session state is used; if UI seems stale, restart Streamlit or clear the app cache.

## Security & Privacy

This project sends resume text to a generative AI API. Be mindful of PII and organizational policies before uploading sensitive documents. If you plan to use this in production, consider data retention and encryption policies.

## Contributing

Contributions are welcome. Open an issue or submit a pull request with clear intent and tests where appropriate.

## License

This project does not include a license file. Add a license of your choice (e.g., MIT) if you intend to open-source it.

## Contact

For questions or help, open an issue in the repository or contact the project owner.
