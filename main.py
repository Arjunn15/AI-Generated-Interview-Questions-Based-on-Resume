import streamlit as st
from google import genai 
import pdfplumber
import spacy
import os
import json # Import for handling structured data (JSON)
from dotenv import load_dotenv

# 1. Loading Environment Variables
load_dotenv()
api_key = os.getenv("GOOGLE_API_KEY")

# 2. Configure Page Settings (Must be the first Streamlit command)
st.set_page_config(
    page_title="AI Interview Pro", 
    page_icon="🔥", 
    layout="wide",
    initial_sidebar_state="collapsed" 
)

# 3. Load NLP Model
@st.cache_resource
def load_nlp():
    try:
        return spacy.load("en_core_web_sm")
    except OSError:
        return None

nlp = load_nlp()

# --- HELPER FUNCTIONS ---

def extract_text(uploaded_file):
    """Extract text from PDF."""
    text = ""
    with pdfplumber.open(uploaded_file) as pdf:
        for page in pdf.pages:
            text += page.extract_text() or ""
    return text

def analyze_resume(text):
    """Extract entities using SpaCy."""
    doc = nlp(text)
    data = {
        "Companies": [ent.text for ent in doc.ents if ent.label_ == "ORG"],
        "Locations": [ent.text for ent in doc.ents if ent.label_ == "GPE"],
        "Dates": [ent.text for ent in doc.ents if ent.label_ == "DATE"]
    }
    for key in data:
        data[key] = list(set(data[key]))[:5]
    return data

def generate_ai_response_json(prompt, num_questions):
    """Call Gemini API and request a structured JSON response."""
    if not api_key:
        return "⚠️ Error: API Key missing. Check .env file."
    
    try:
        client = genai.Client(api_key=api_key)
        
        # Define the desired JSON structure for the Q&A pairs
        schema = {
            "type": "ARRAY",
            "items": {
                "type": "OBJECT",
                "properties": {
                    "question": {"type": "STRING", "description": "The specific interview question."},
                    "answer": {"type": "STRING", "description": "A concise, detailed model answer for the question."}
                },
                "required": ["question", "answer"]
            }
        }
        
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=prompt,
            config={
                "response_mime_type": "application/json",
                "response_schema": schema,
                "temperature": 0.7 
            }
        )
        
        # The response.text is a JSON string, so we parse it
        return json.loads(response.text)
        
    except Exception as e:
        st.error(f"Error connecting to AI. Details: {e}")
        return None

# --- SESSION STATE MANAGEMENT (Retained) ---
if "page" not in st.session_state:
    st.session_state.page = "home"
if "resume_text" not in st.session_state:
    st.session_state.resume_text = ""
if "analysis" not in st.session_state:
    st.session_state.analysis = None
if "generated_questions_data" not in st.session_state:
    st.session_state.generated_questions_data = None # Store as structured list/JSON data

# --- NAVIGATION FUNCTIONS (Retained) ---
def go_to_upload():
    st.session_state.page = "upload"

def go_home():
    st.session_state.page = "home"
    st.session_state.resume_text = ""
    st.session_state.analysis = None
    st.session_state.generated_questions_data = None

# ==========================================
# PAGE 1: ATTRACTIVE DASHBOARD (HOME)
# ==========================================
if st.session_state.page == "home":
    # Changed title color to Teal/Cyan
    st.markdown("<h1 style='text-align: center; color: #00BCD4;'>🔥 AI Interview Pro Dashboard</h1>", unsafe_allow_html=True)
    st.markdown("<p style='text-align: center;'>Leverage NLP and Generative AI to master your next interview.</p>", unsafe_allow_html=True)
    
    # Updated placeholder image color to deep gray background, white text
    st.image("https://placehold.co/800x200/333744/FFFFFF?text=INTERVIEW+PREP+SYSTEM", use_container_width=True)

    st.markdown("---")
    
    # --- START OF CLEANED DASHBOARD LAYOUT ---
    
    # Using a single column centered layout for the "Get Started" section
    col1, col_center, col2 = st.columns([1, 4, 1])

    with col_center:
        st.subheader("🚀 Get Started")
        
        # Updated box background color for aesthetic improvement
        st.markdown("""
        <div style="background-color: #333744; padding: 25px; border-radius: 10px; text-align: center;">
            <h4>Upload your resume (PDF) to initiate a powerful, personalized analysis.</h4>
            <p>The system will use NLP to extract your experience and generate custom interview questions and model answers.</p>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("<br>", unsafe_allow_html=True)
        
        # THE BIG BUTTON TO START
        st.button("🚀 UPLOAD RESUME AND START ANALYSIS", on_click=go_to_upload, type="primary", use_container_width=True)
    
    # --- END OF CLEANED DASHBOARD LAYOUT ---
    
    st.markdown("---")
    st.markdown(f"<p style='font-size: 12px; text-align: center;'>Status: {'✅ API Connected (gemini-2.5-flash)' if api_key else '❌ API Key Missing in .env'}</p>", unsafe_allow_html=True)
    

# ==========================================
# PAGE 2: UPLOAD & GENERATE (THE APP)
# ==========================================
elif st.session_state.page == "upload":
    
    st.button("← Back to Dashboard", on_click=go_home)
    
    # CENTERING THE TITLE AND SUBTITLE using Markdown
    st.markdown("<h1 style='text-align: center;'>📄 Resume Analyzer & Interviewer</h1>", unsafe_allow_html=True)
    st.markdown("<p style='text-align: center;'>Analyze your document with NLP, then generate your custom interview.</p>", unsafe_allow_html=True)
    
    # 1. UPLOAD SECTION
    # Using columns to help center the uploader visually
    c_left, c_upload, c_right = st.columns([1, 2, 1])
    with c_upload:
        uploaded_file = st.file_uploader("Upload your Resume (PDF)", type="pdf")
    
    if uploaded_file:
        # Process Resume
        if not st.session_state.resume_text:
            with st.spinner("Analyzing document with NLP..."):
                text = extract_text(uploaded_file)
                st.session_state.resume_text = text
                if nlp:
                    st.session_state.analysis = analyze_resume(text)
                st.rerun()

    # 2. SHOW ANALYSIS (If resume is loaded)
    if st.session_state.resume_text and st.session_state.analysis:
        st.divider()
        st.subheader("🔍 Profile Insights (NLP Analysis)")
        
        # Display extracted NLP data in a border container
        with st.container(border=True):
            st.markdown("<h5>Data Extracted by SpaCy (Named Entity Recognition)</h5>", unsafe_allow_html=True)
            c1, c2, c3 = st.columns(3)
            
            with c1:
                st.metric(label="Key Organizations", value=len(st.session_state.analysis["Companies"]))
                st.caption(", ".join(st.session_state.analysis["Companies"]) or "N/A")
            with c2:
                st.metric(label="Locations/Cities", value=len(st.session_state.analysis["Locations"]))
                st.caption(", ".join(st.session_state.analysis["Locations"]) or "N/A")
            with c3:
                st.metric(label="Timeline References", value=len(st.session_state.analysis["Dates"]))
                st.caption(", ".join(st.session_state.analysis["Dates"]) or "N/A")
        
        st.divider()

        # 3. QUESTION SETTINGS
        st.subheader("⚙️ Configure Interview Settings")
        
        with st.form("interview_form"):
            col_a, col_b, col_c = st.columns(3)
            
            with col_a:
                q_type = st.radio("Question Type", ["Technical (Hard Skills)", "HR (Behavioral)"], key="q_type")
            
            with col_b:
                difficulty = st.select_slider("Difficulty", options=["Easy", "Medium", "Hard", "Expert"], value="Medium", key="difficulty")
                
            with col_c:
                num_questions = st.number_input("Number of Questions", min_value=1, max_value=20, value=10, key="num_q")

            submitted = st.form_submit_button("⚡ Generate Questions & Model Answers", type="primary", use_container_width=True)

            if submitted:
                # Prompt the model to return JSON with both Q and A
                prompt = f"""
                Act as a Professional Interviewer. Your task is to generate a list of Question and Answer pairs in the requested JSON format.
                Resume Context: {st.session_state.resume_text[:4000]}
                
                Task: Generate exactly {num_questions} unique {difficulty}-level {q_type} interview questions. 
                For each question, provide a detailed model answer that an ideal candidate would give based on the resume.
                """
                
                with st.spinner(f"Generating {num_questions} Q&A pairs..."):
                    qa_data = generate_ai_response_json(prompt, num_questions)
                    
                    if qa_data:
                        st.session_state.generated_questions_data = qa_data
                    st.rerun()

    # 5. SHOW RESULTS
    if st.session_state.generated_questions_data:
        st.divider()
        st.subheader("📝 Your Interview Questions & Model Answers")
        
        st.info("Click the question to reveal the model answer.")

        # Loop through the structured list of questions
        for i, item in enumerate(st.session_state.generated_questions_data):
            question = item.get('question', f"Question {i+1} not generated.")
            answer = item.get('answer', "Model answer missing.")
            
            # Use st.expander to hide the answer initially
            with st.expander(f"**{i+1}.** {question}"):
                st.markdown("**Model Answer:**")
                st.write(answer)