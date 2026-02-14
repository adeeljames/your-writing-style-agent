import streamlit as st
import os
from dotenv import load_dotenv
from utils import scrape_url, clean_text, extract_text_from_pdf, create_pdf
from vector_store import VectorStorage
from agentagno import StyleEngine

# Load environment variables
load_dotenv()

# Page Config
st.set_page_config(page_title="Personal Writing Style AI Agent", layout="wide", page_icon="✍️")

# Initialize Session State
if "page" not in st.session_state:
    st.session_state.page = "Upload Samples"
if "samples" not in st.session_state:
    st.session_state.samples = []
if "style_profile" not in st.session_state:
    st.session_state.style_profile = ""
if "history" not in st.session_state:
    st.session_state.history = []

# Initialize Engines
def get_engines():
    return VectorStorage(), StyleEngine()

vector_store, style_engine = get_engines()

# Navigation
st.sidebar.title("Navigation")
page = st.sidebar.radio("Go to", ["Upload Samples", "Style Analysis Results", "Generate Content"], index=["Upload Samples", "Style Analysis Results", "Generate Content"].index(st.session_state.page))

if page != st.session_state.page:
    st.session_state.page = page
    st.rerun()

# --- Page 1: Upload Samples ---
if st.session_state.page == "Upload Samples":
    st.title("✍️ Upload Your Writing Samples")
    st.markdown("Upload 3-5 samples of your writing (articles, blog posts, etc.) to analyze your unique style.")
    
    # URL Input
    st.subheader("Add Content via URL")
    url_input = st.text_input("Paste article URL here")
    if st.button("Add URL"):
        if url_input:
            with st.spinner("Scraping URL..."):
                text = scrape_url(url_input)
                if not text.startswith("Error"):
                    st.session_state.samples.append(clean_text(text))
                    st.success(f"Added content from {url_input}")
                else:
                    st.error(text)
        else:
            st.warning("Please enter a URL.")

    # File Upload
    st.subheader("Upload Text or PDF Files")
    uploaded_files = st.file_uploader("Choose files", type=["txt", "pdf"], accept_multiple_files=True)
    if st.button("Add Uploaded Files"):
        if uploaded_files:
            for uploaded_file in uploaded_files:
                if uploaded_file.name.endswith(".pdf"):
                    text = extract_text_from_pdf(uploaded_file)
                else:
                    text = uploaded_file.read().decode("utf-8")
                
                if not text.startswith("Error"):
                    st.session_state.samples.append(clean_text(text))
                else:
                    st.error(text)
            st.success(f"Processed {len(uploaded_files)} files.")
        else:
            st.warning("Please upload files first.")

    # Direct Text Paste
    st.subheader("Paste Text Directly")
    pasted_text = st.text_area("Paste your writing sample here", height=200)
    if st.button("Add Pasted Text"):
        if pasted_text:
            st.session_state.samples.append(clean_text(pasted_text))
            st.success("Added pasted text.")
        else:
            st.warning("Please paste some text.")

    st.divider()
    st.write(f"**Current Samples:** {len(st.session_state.samples)}")
    if st.session_state.samples:
        if st.button("Clear All Samples"):
            st.session_state.samples = []
            st.rerun()
            
        if st.button("Analyze Style 🚀", type="primary"):
            if len(st.session_state.samples) >= 1: # Lowering to 1 for easier testing, though 3-5 is recommended
                with st.spinner("Analyzing your writing style... this may take a moment."):
                    try:
                        profile = style_engine.analyze_style(st.session_state.samples)
                        st.session_state.style_profile = profile
                        # Store in Pinecone
                        vector_store.upsert_style_profile(
                            user_id="default_user", # Mock user ID
                            profile_text=profile,
                            metadata={"profile": profile}
                        )
                        st.session_state.page = "Style Analysis Results"
                        st.rerun()
                    except Exception as e:
                        st.error(f"Analysis failed: {str(e)}")
            else:
                st.warning("Please add at least 1 sample for analysis (3-5 recommended).")

# --- Page 2: Style Analysis Results ---
elif st.session_state.page == "Style Analysis Results":
    st.title("📊 Your Unique writing Style Profile")
    
    if st.session_state.style_profile:
        st.markdown(st.session_state.style_profile)
        
        if st.button("Proceed to Generate Content ✍️", type="primary"):
            st.session_state.page = "Generate Content"
            st.rerun()
            
        if st.button("Back to Upload"):
            st.session_state.page = "Upload Samples"
            st.rerun()
    else:
        st.info("No style profile found. Please upload samples and run analysis first.")
        if st.button("Go to Upload Page"):
            st.session_state.page = "Upload Samples"
            st.rerun()

# --- Page 3: Generate Content ---
elif st.session_state.page == "Generate Content":
    st.title("✨ Generate Content in Your Style")
    
    if not st.session_state.style_profile:
        st.warning("Please complete style analysis first.")
        if st.button("Go to Analysis"):
            st.session_state.page = "Upload Samples"
            st.rerun()
    else:
        with st.expander("View Your Style Profile"):
            st.markdown(st.session_state.style_profile)
            
        topic = st.text_input("What topic do you want to write about?", placeholder="e.g. The future of AI in content creation")
        content_type = st.selectbox("Content Type", ["Article", "Blog Post", "Email", "Social Post"])
        
        if st.button("Generate Content 🚀", type="primary"):
            if topic:
                with st.spinner(f"Generating your {content_type}..."):
                    try:
                        generated_text = style_engine.generate_content(topic, content_type, st.session_state.style_profile)
                        st.session_state.history.append({"topic": topic, "type": content_type, "content": generated_text})
                        st.markdown("### Generated Content")
                        st.markdown(generated_text)
                        
                        st.download_button(
                            label="Download Output (Markdown)",
                            data=generated_text,
                            file_name=f"{topic.replace(' ', '_')}_{content_type.lower()}.md",
                            mime="text/markdown"
                        )
                        
                        # Generate PDF
                        pdf_data = create_pdf(generated_text)
                        st.download_button(
                            label="Download Output (PDF)",
                            data=pdf_data,
                            file_name=f"{topic.replace(' ', '_')}_{content_type.lower()}.pdf",
                            mime="application/pdf"
                        )
                    except Exception as e:
                        st.error(f"Generation failed: {str(e)}")
            else:
                st.warning("Please enter a topic.")
        
        if st.session_state.history:
            st.divider()
            st.subheader("Previous Generations")
            for i, item in enumerate(reversed(st.session_state.history)):
                with st.expander(f"{item['type']}: {item['topic']}"):
                    st.markdown(item['content'])
