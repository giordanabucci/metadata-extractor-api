import os
import streamlit as st
import requests

st.set_page_config(
    page_title="Scientific Metadata Extractor", 
    page_icon="📄", 
    layout="wide"
)

st.title("📄 Scientific Metadata Extractor")
st.markdown("Upload a scientific paper in PDF format to extract structured metadata using Gemini.")

API_URL = os.getenv("API_URL", "http://api:8080/api/v1/extract")

# File Uploader with strict PDF restriction
uploaded_file = st.file_uploader(
    "Choose a scientific article (PDF only)", 
    type=["pdf"], 
    accept_multiple_files=False
)

if uploaded_file is not None:
    st.success(f"File '{uploaded_file.name}' successfully loaded.")
    
    if st.button("Extract Metadata", type="primary"):
        with st.spinner("Processing document and extracting fields..."):
            try:
                files = {
                    "file": (
                        uploaded_file.name, 
                        uploaded_file.getvalue(), 
                        "application/pdf"
                    )
                }
                
                response = requests.post(API_URL, files=files, timeout=120)
                
                if response.status_code == 200:
                    result = response.json()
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
                            st.write(f"**Authors:** {', '.join(data.get('authors', []))}")
                            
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

                        with col2:
                            # Self-Reflection Visual Block
                            if data.get("self_reflection"):
                                st.header("🔍 Model Self-Reflection")
                                reflection = data.get("self_reflection", {})
                                score = reflection.get("confidence_score", 0)
                                
                                # Display confidence with a color indicator
                                if score >= 85:
                                    st.success(f"**Confidence Score:** {score}%")
                                elif score >= 60:
                                    st.warning(f"**Confidence Score:** {score}%")
                                else:
                                    st.error(f"**Confidence Score:** {score}%")
                                
                                st.progress(score / 100)
                                
                                st.markdown("**Extraction Notes & Warnings:**")
                                for note in reflection.get("extraction_notes", []):
                                    st.caption(f"⚠️ {note}")
                                st.markdown("---")
                                
                            # Conditional rendering for AI/ML papers
                            if data.get("is_ai_article"):
                                st.header("🤖 Machine Learning Pipeline")
                                pipeline = data.get("ai_pipeline", {}) or {}
                                
                                st.write(f"**Dataset Name:** {pipeline.get('dataset_name', 'N/A')}")
                                st.write(f"**Dataset Description:** {pipeline.get('dataset_description', 'N/A')}")
                                
                                st.markdown("**Data Preprocessing Steps:**")
                                for step in pipeline.get("data_preprocessing", []):
                                    st.markdown(f"- {step}")
                                    
                                st.write(f"**AI/ML Models:** {', '.join(pipeline.get('ai_models', []))}")
                                st.write(f"**Evaluation Strategy:** {pipeline.get('evaluation', 'N/A')}")
                                st.write(f"**Target Metrics:** {', '.join(pipeline.get('metrics', []))}")
                                
                                st.header("📊 Results by Metric")
                                for metric_res in data.get("results_by_metric", []):
                                    st.metric(
                                        label=metric_res.get("metric_name"), 
                                        value=metric_res.get("value")
                                    )
                            else:
                                st.info("This paper was not classified as an Applied AI or Supervised ML article.")
                                
                            # Infrastructure metrics block
                            if usage:
                                st.header("⚙️ API Metrics")
                                st.write(f"**Prompt Tokens:** {usage.get('prompt_tokens')}")
                                st.write(f"**Completion Tokens:** {usage.get('completion_tokens')}")
                                st.write(f"**Total Tokens:** {usage.get('total_tokens')}")
                else:
                    st.error(f"Backend API error ({response.status_code}): {response.text}")
                    
            except requests.exceptions.RequestException as e:
                st.error(f"Failed to connect to the backend API: {str(e)}")
            except Exception as e:
                st.error(f"An unexpected error occurred: {str(e)}")