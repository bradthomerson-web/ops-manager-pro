import streamlit as st
import google.generativeai as genai
import tempfile
import os

st.set_page_config(page_title="Ops Manager Pro", page_icon="🚛")

st.title("🚛 [Incident Report Logistics] Logistics Command")
st.subheader("Automated Logistics Reporting & Compliance")

# Load the key from the cloud secrets
try:
    api_key = st.secrets["GOOGLE_API_KEY"]
except:
    # Fallback for local testing if secrets aren't set up
    api_key = st.text_input("Enter API Key:", type="password")

if not api_key:
    st.warning("System locked. Waiting for credentials.")
    st.stop()

genai.configure(api_key=api_key)

generation_config = {
  "temperature": 0.4, # Lower temperature = more precise/less creative
  "top_p": 0.95,
  "top_k": 64,
  "max_output_tokens": 8192,
}

# THE OPS MANAGER BRAIN
system_instruction = """
**Role:** You are an expert Logistics Operations Manager.
**Goal:** Analyze the driver's input (voice note or text) regarding ANY type of delivery issue (Medical, Construction, Retail, or Food) and generate a formal corporate incident report.


**Instructions:**
1. **Analyze** the input for key details: Driver Name, Location, Issue, and Resolution.
2. **Generate** the following 2 operational assets:

    **ASSET 1: Formal Incident Report (Internal)**
    * **Date/Time:** [Current Date]
    * **Driver/Unit:** [Extract from input]
    * **Location:** [Extract from input]
    * **Incident Summary:** A concise, professional summary of what went wrong.
    * **Action Taken:** What the driver did to fix it.
    * **Root Cause:** One sentence on why this happened (e.g., "Dock congestion," "Packaging failure").

    **ASSET 2: Client Communication Email**
    * **Subject:** Update regarding delivery for [Location]
    * **Body:** A polite, professional email to the client explaining the delay/issue without blaming the driver. Focus on the solution.

**Tone:** Professional, objective, concise. No fluff.
**Output Format:** Use Markdown. Separate assets with horizontal rules.
"""

model = genai.GenerativeModel(
  model_name="gemini-2.5-flash", # Using 1.5 for speed and reliability
  generation_config=generation_config,
  system_instruction=system_instruction,
)

# --- THE INTERFACE ---
tab1, tab2 = st.tabs(["📝 Driver Log", "📁 Upload Evidence"])

with tab1:
    user_text = st.text_area("Driver Notes / Dispatch Log:", height=150)
    if st.button("Generate Report 🚀"):
        if not user_text:
            st.warning("Enter driver notes first.")
        else:
            with st.spinner("Processing Incident Report..."):
                response = model.generate_content(user_text)
                st.markdown("---")
                st.markdown(response.text)

with tab2:
    uploaded_file = st.file_uploader("Upload Voice Note or Photo:", type=["mp3", "wav", "mp4", "jpg", "png", "pdf"])
    
    if uploaded_file is not None:
        if st.button("Analyze Evidence 🚀"):
            with st.spinner("Analyzing file content..."):
                try:
                    with tempfile.NamedTemporaryFile(delete=False, suffix=f".{uploaded_file.name.split('.')[-1]}") as tmp_file:
                        tmp_file.write(uploaded_file.getvalue())
                        tmp_path = tmp_file.name

                    remote_file = genai.upload_file(tmp_path)
                    response = model.generate_content([remote_file, "Generate the Incident Report and Client Email based on this."])
                    
                    os.remove(tmp_path)
                    st.markdown("---")
                    st.markdown(response.text)
                    
                except Exception as e:
                    st.error(f"Error: {e}")
