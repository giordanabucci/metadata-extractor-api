# metadata-extractor-api

This API receives PDF files, extracts text with the `pypdf` library, and structures data via the Gemini model (Google GenAI). The JSON output contains the title, authors, abstract, hypotheses, methodology, and conclusion from the text.

## Specifications

* **Language:** Python 3.11
* **Framework:** FastAPI
* **AI Integration:** Gemini 1.5 Flash
* **Containerization:** Docker
* **Validation:** Pydantic

## Architecture

The system converts research documents into structured data. The container architecture allows integration with AI pipelines in production environments. The directory structure and the Python code facilitate version control and data management in future steps.