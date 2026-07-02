import os
import json
import pandas as pd
import streamlit as st
import requests
from datetime import datetime

st.set_page_config(
    page_title="Scientific Metadata Extractor", 
    page_icon="📄", 
    layout="wide"
)

API_URL = os.getenv("API_URL", "http://api:8080/api/v1/extract")
HISTORY_FILE = "/tmp/history.json"

def save_to_history(data: dict, usage: dict):
    """Saves a summary of the extraction to a local JSON file for the dashboard."""
    history = []
    if os.path.exists(HISTORY_FILE):
        try:
            with open(HISTORY_FILE, "r") as f:
                history = json.load(f)
        except json.JSONDecodeError:
            pass
            
    entry = {
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "title": data.get("title", "Unknown Title"),
        "is_scientific": data.get("is_scientific_paper", False),
        "is_ai": data.get("is_ai_article", False),
        "total_tokens": usage.get("total_tokens", 0) if usage else 0
    }
    
    if data.get("is_ai_article") and data.get("ai_pipeline"):
        entry["models"] = data["ai_pipeline"].get("ai_models", [])
        entry["metrics"] = data["ai_pipeline"].get("metrics", [])
        
    history.append(entry)
    
    with open(HISTORY_FILE, "w") as f:
        json.dump(history, f, indent=4)

def generate_markdown(data: dict, usage: dict) -> str:
    md = f"# {data.get('title', 'Untitled Article')}\n\n"
    md += f"**Authors:** {', '.join(data.get('authors', [])) or 'N/A'}\n\n"
    md += f"## Abstract\n{data.get('abstract', 'N/A')}\n\n"
    
    md += "## Hypotheses\n"
    for h in data.get('hypotheses', []):
        md += f"- {h}\n"
    md += "\n"
    
    md += f"## Methodology Summary\n{data.get('methodology', 'N/A')}\n\n"
    md += f"## Core Results\n{data.get('results', 'N/A')}\n\n"
    md += f"## Conclusion\n{data.get('conclusion', 'N/A')}\n\n"
    
    if data.get("is_ai_article"):
        pipeline = data.get("ai_pipeline", {}) or {}
        md += "## Machine Learning Pipeline\n"
        md += f"- **Dataset Name:** {pipeline.get('dataset_name', 'N/A')}\n"
        md += f"- **Dataset Description:** {pipeline.get('dataset_description', 'N/A')}\n"
        md += "- **Data Preprocessing Steps:**\n"
        for step in pipeline.get('data_preprocessing', []):
            md += f"  - {step}\n"
        md += f"- **AI/ML Models:** {', '.join(pipeline.get('ai_models', []))}\n"
        md += f"- **Evaluation Strategy:** {pipeline.get('evaluation', 'N/A')}\n"
        md += f"- **Target Metrics:** {', '.join(pipeline.get('metrics', []))}\n\n"
        
        md += "## Results by Metric\n"
        for m in data.get('results_by_metric', []):
            md += f"- **{m.get('metric_name')}:** {m.get('value')}\n"
        md += "\n"
        
    if data.get("self_reflection"):
        reflection = data.get("self_reflection", {})
        md += "## Model Self-Reflection\n"
        md += f"- **Confidence Score:** {reflection.get('confidence_score', 0)}%\n"
        md += "- **Extraction Notes:**\n"
        for note in reflection.get('extraction_notes', []):
            md += f"  - {note}\n"
        md += "\n"
        
    if usage:
        md += "## API Metrics\n"
        md += f"- **Total Tokens:** {usage.get('total_tokens')}\n"
        
    return md

def generate_bibtex(data: dict) -> str:
    authors_list = data.get('authors', [])
    title = data.get('title', 'Untitled Article')
    current_year = datetime.now().year
    
    primary_author = "unknown"
    if authors_list:
        first_author = authors_list[0].strip()
        primary_author = first_author.split()[-1].lower() if " " in first_author else first_author.lower()
    
    first_word_title = title.split()[0].lower() if title.split() else "article"
    first_word_title = "".join(c for c in first_word_title if c.isalnum())
    citation_key = f"{primary_author}{current_year}{first_word_title}"
    
    bibtex_authors = " and ".join(authors_list) if authors_list else "Unknown Authors"
    
    bibtex = f"@article{{{citation_key},\n"
    bibtex += f"  author  = {{{bibtex_authors}}},\n"
    bibtex += f"  title   = {{{title}}},\n"
    bibtex += f"  year    = {{{current_year}}},\n"
    bibtex += f"  note    = {{Extracted via Scientific Metadata Extractor}}\n"
    bibtex += "}"
    return bibtex


st.title("📄 Scientific Metadata Extractor")

# Create Tabs
tab_extractor, tab_dashboard = st.tabs(["🔍 Paper Extractor", "📊 Analytics Dashboard"])

# ==========================================
# TAB 1: EXTRACTOR
# ==========================================
with tab_extractor:
    st.markdown("Upload a scientific paper in PDF format to extract structured metadata using Gemini.")

    uploaded_file = st.file_uploader(
        "Choose a scientific article (PDF only)", 
        type=["pdf"], 
        accept_multiple_files=False
    )

    if uploaded_file is None:
        st.session_state.clear()
    elif "last_uploaded_file" not in st.session_state or st.session_state.last_uploaded_file != uploaded_file.name:
        st.session_state.clear()
        st.session_state.last_uploaded_file = uploaded_file.name

    if uploaded_file is not None:
        st.success(f"File '{uploaded_file.name}' ready for processing.")
        
        if st.button("Extract Metadata", type="primary") and "api_data" not in st.session_state:
            with st.spinner("Processing document and extracting fields..."):
                try:
                    files = {"file": (uploaded_file.name, uploaded_file.getvalue(), "application/pdf")}
                    response = requests.post(API_URL, files=files, timeout=120)
                    
                    if response.status_code == 200:
                        st.session_state.api_data = response.json()
                        # Save to dashboard history
                        save_to_history(st.session_state.api_data.get("data", {}), st.session_state.api_data.get("usage", {}))
                    else:
                        st.error(f"Backend API error ({response.status_code}): {response.text}")
                        
                except requests.exceptions.RequestException as e:
                    st.error(f"Failed to connect to the backend API: {str(e)}")
                except Exception as e:
                    st.error(f"An unexpected error occurred: {str(e)}")
        
        if "api_data" in st.session_state:
            result = st.session_state.api_data
            data = result.get("data", {})
            usage = result.get("usage", {})
            
            if not data.get("is_scientific_paper"):
                st.error("⚠️ The uploaded document was not recognized as a scientific article, paper, or academic study.")
                st.info("Extraction halted. Only infrastructure metrics are available for this file.")
                if usage:
                    st.header("⚙️ API Metrics")
                    st.write(f"**Prompt Tokens:** {usage.get('prompt_tokens')}")
                    st.write(f"**Completion Tokens:** {usage.get('completion_tokens')}")
                    st.write(f"**Total Tokens:** {usage.get('total_tokens')}")
            else:
                col1, col2 = st.columns([2, 1])
                with col1:
                    st.header("📄 Article Core Metadata")
                    st.subheader(data.get("title", "Title not found"))
                    st.write(f"**Authors:** {', '.join(data.get('authors', [])) or 'N/A'}")
                    
                    st.markdown("### Abstract")
                    st.write(data.get("abstract", ""))
                    
                    st.markdown("### Hypotheses")
                    for hypothesis in data.get("hypotheses", []):
                        st.markdown(f"- {hypothesis}")
                        
                    st.markdown("### Methodology Summary")
                    st.write(data.get("methodology", ""))
                    
                    st.markdown("### Core Results")
                    st.write(data.get("results", ""))
                    
                    st.markdown("### Conclusion")
                    st.write(data.get("conclusion", ""))

                    if usage:
                        st.header("⚙️ API Metrics")
                        st.write(f"**Prompt Tokens:** {usage.get('prompt_tokens')}")
                        st.write(f"**Completion Tokens:** {usage.get('completion_tokens')}")
                        st.write(f"**Total Tokens:** {usage.get('total_tokens')}")

                with col2:
                    st.header("📥 Export Options")
                    markdown_text = generate_markdown(data, usage)
                    bibtex_text = generate_bibtex(data)
                    
                    st.download_button("Download Summary (Markdown)", data=markdown_text, file_name=f"summary_{uploaded_file.name.replace('.pdf', '')}.md", mime="text/markdown", use_container_width=True)
                    st.download_button("Download Citation (BibTeX)", data=bibtex_text, file_name=f"citation_{uploaded_file.name.replace('.pdf', '')}.bib", mime="text/plain", use_container_width=True)
                    st.markdown("---")

                    if data.get("self_reflection"):
                        st.header("🔍 Model Self-Reflection")
                        reflection = data.get("self_reflection", {})
                        score = reflection.get("confidence_score", 0)
                        
                        if score >= 85: st.success(f"**Confidence Score:** {score}%")
                        elif score >= 60: st.warning(f"**Confidence Score:** {score}%")
                        else: st.error(f"**Confidence Score:** {score}%")
                        
                        st.progress(score / 100)
                        for note in reflection.get("extraction_notes", []):
                            st.caption(f"⚠️ {note}")
                        st.markdown("---")

                    if data.get("is_ai_article"):
                        st.header("🤖 Machine Learning Pipeline")
                        pipeline = data.get("ai_pipeline", {}) or {}
                        
                        st.write(f"**Dataset Name:** {pipeline.get('dataset_name', 'N/A')}")
                        st.markdown("**Preprocessing:**")
                        for step in pipeline.get("data_preprocessing", []): st.markdown(f"- {step}")
                        st.write(f"**Models:** {', '.join(pipeline.get('ai_models', []))}")
                        st.write(f"**Evaluation:** {pipeline.get('evaluation', 'N/A')}")
                        
                        st.header("📊 Results by Metric")
                        for metric_res in data.get("results_by_metric", []):
                            st.metric(label=metric_res.get("metric_name"), value=metric_res.get("value"))
                    else:
                        st.info("This paper was not classified as an Applied AI or Supervised ML article.")

# ==========================================
# TAB 2: DASHBOARD
# ==========================================
with tab_dashboard:
    col_title, col_btn = st.columns([4, 1])
    
    with col_title:
        st.header("📈 Historical Execution Analytics")
        st.markdown("Monitor API token consumption and analyze trends.")
        
    with col_btn:
        st.write("") # Espaçamento para alinhar com o título
        if st.button("🗑️ Clear History", type="secondary", use_container_width=True):
            if os.path.exists(HISTORY_FILE):
                with open(HISTORY_FILE, "w") as f:
                    json.dump([], f)
                st.rerun() # Força o recarregamento imediato da tela
    
    if not os.path.exists(HISTORY_FILE):
        st.info("No historical data found. Process a paper in the Extractor tab to populate this dashboard.")
    else:
        try:
            with open(HISTORY_FILE, "r") as f:
                history_data = json.load(f)
                
            if not history_data:
                 st.info("History file is empty. Process a paper to see analytics.")
            else:
                df = pd.DataFrame(history_data)
                
                # --- Top Level Metrics ---
                m1, m2, m3, m4 = st.columns(4)
                m1.metric("Total Papers Processed", len(df))
                m2.metric("Valid Scientific Papers", len(df[df["is_scientific"] == True]))
                m3.metric("AI/ML Applied Papers", len(df[df["is_ai"] == True]))
                m4.metric("Total API Tokens Used", df["total_tokens"].sum())
                
                st.markdown("---")
                
                # --- Infrastructure Analytics ---
                st.subheader("Token Consumption Over Time")
                chart_data = df[['timestamp', 'total_tokens']].set_index('timestamp')
                st.line_chart(chart_data)
                
                st.markdown("---")
                
                # --- Data Science Analytics ---
                ai_df = df[df["is_ai"] == True].copy()
                
                if not ai_df.empty:
                    col_chart1, col_chart2 = st.columns(2)
                    
                    with col_chart1:
                        st.subheader("Top AI/ML Models Used")
                        if "models" in ai_df.columns:
                            models_exploded = ai_df.explode("models")
                            model_counts = models_exploded["models"].value_counts()
                            if not model_counts.empty:
                                st.bar_chart(model_counts)
                            else:
                                st.write("No model data extracted yet.")
                                
                    with col_chart2:
                        st.subheader("Most Frequent Evaluation Metrics")
                        if "metrics" in ai_df.columns:
                            metrics_exploded = ai_df.explode("metrics")
                            metrics_counts = metrics_exploded["metrics"].value_counts()
                            if not metrics_counts.empty:
                                st.bar_chart(metrics_counts)
                            else:
                                st.write("No metric data extracted yet.")
                else:
                    st.info("Process at least one AI/ML paper to see modeling analytics.")
                    
        except Exception as e:
            st.error(f"Error loading dashboard data: {str(e)}")