# 📄 Scientific Metadata Extractor

An intelligent, multimodal pipeline designed to extract structured metadata from scientific papers using **Google Gemini 3.5 Flash**. Built with a microservices architecture, this application features a robust FastAPI backend and an interactive Streamlit frontend dashboard.

[![Python](https://img.shields.io/badge/Python-3.12-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.139.0-009688.svg)](https://fastapi.tiangolo.com/)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.58.0-FF4B4B.svg)](https://streamlit.io/)
[![Google Cloud Run](https://img.shields.io/badge/Deployed_on-Cloud_Run-4285F4.svg)](https://cloud.google.com/run)

## 🔗 Live Demo (Cloud Run)
- **Interactive website:** https://metadata-extractor-frontend-499412997238.us-central1.run.app
- **API Swagger UI:** https://metadata-extractor-api-499412997238.us-central1.run.app/docs

## ✨ Core Features

### AI Extraction Engine
* **Strict Domain Validation:** The model autonomously determines if the uploaded document is a valid academic paper before proceeding with deep extraction, blocking non-academic documents (e.g., manuals, receipts).
* **AI/ML Pipeline Discretization:** For papers focused on Applied AI/Supervised Learning, the API specifically extracts datasets, preprocessing steps, algorithms, evaluation strategies, and performance metrics.
* **Self-Reflection Module:** The AI evaluates its own extraction confidence (0-100%) and provides explicit notes on missing or ambiguous data.
* **Resilience & Fallback:** The system implements an automated fallback mechanism across multiple Gemini models (`gemini-2.5-flash`, `gemini-2.0-flash`, `gemini-1.5-pro`) to bypass rate limits or temporary outages.

### Analytics & User Experience
* **Session State Management:** Prevents unnecessary API calls and data loss during UI interactions.

## 🏗️ Architecture

This system utilizes a two-tier microservices architecture to separate processing logic from presentation:

* **Backend (FastAPI):** A robust REST API that handles file parsing and orchestration. Instead of relying on fragile OCR or text-chunking libraries, the API sends the raw PDF binary directly to the Gemini Multimodal engine. This approach preserves the structural integrity of tables, mathematical formulas, and complex academic diagrams.
* **Frontend (Streamlit):** An interactive, reactive dashboard that manages user sessions, visualizes extracted metadata, and handles client-side state without redundant server calls.

## 🛠️ Technology Stack

The environment operates with strictly pinned dependencies for maximum reproducibility:

* **Core AI:** `google-genai` (2.10.0), `google` (3.0.0)
* **Backend:** `fastapi` (0.139.0), `uvicorn` (0.49.0), `python-multipart` (0.0.32)
* **Data Validation:** `pydantic` (2.13.4), `pydantic-settings` (2.14.2)
* **Frontend & Data Science:** `streamlit` (1.58.0), `pandas` (3.0.3), `numpy` (2.5.0)
* **Utilities:** `requests` (2.34.2), `pypdf` (6.14.2), `python-dotenv` (1.2.2)

---

## 🚀 Local Development Setup

To run this architecture locally, ensure you have [Docker](https://www.docker.com/) installed.

### 1. Clone the repository
```bash
git clone <your-repo-url>
cd metadata-extractor-api
```

### 2. Configure the Environment
Create a .env file in the root directory and add your Google AI Studio key:

```
GEMINI_API_KEY="your_api_key_here"
```

### 3. Launch the Microservices
Use Docker Compose to build and start both the API and the Frontend containers:

```Bash
docker compose up --build
```

### 4. Access Local Endpoints
- Frontend UI: http://localhost:8501
- API Documentation: http://localhost:8080/docs

## 📁 Project Structure
```Plaintext
.
├── docker-compose.yaml
├── Dockerfile
├── pyproject.toml
└── src
    ├── app
    │   ├── api          # FastAPI route definitions
    │   ├── core         # Environment configs and logging
    │   ├── schemas      # Pydantic models (Data validation)
    │   ├── services     # AI and PDF processing logic
    │   └── main.py      # Uvicorn entry point
    └── frontend
        └── app.py       # Streamlit UI and Dashboard logic
```
