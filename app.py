import streamlit as st
import google.generativeai as genai
import os
from dotenv import load_dotenv
import PyPDF2
import matplotlib.pyplot as plt
import re

# 1. Load Environment Variables
load_dotenv()
genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))


# 2. Function to extract text from PDF
def get_pdf_text(pdf_file):
    text = ""
    reader = PyPDF2.PdfReader(pdf_file)
    for page in reader.pages:
        text += page.extract_text()
    return text


# 3. Function to get Gemini Response
def get_gemini_response(input_text, prompt):
    # USING THE MODEL THAT WORKS FOR YOU
    model = genai.GenerativeModel('gemini-flash-latest')
    response = model.generate_content([input_text, prompt])
    return response.text


# 4. Function to create the Donut Chart
def plot_donut_chart(percentage):
    fig, ax = plt.subplots(figsize=(6, 6))
    # Data: [Score, Remaining]
    data = [percentage, 100 - percentage]
    colors = ['#4CAF50', '#e0e0e0']  # Green for score, Grey for remaining

    # Create Pie Chart
    wedges, texts = ax.pie(data, startangle=90, colors=colors, wedgeprops=dict(width=0.3))

    # Add Center Text
    ax.text(0, 0, f"{percentage}%", ha='center', va='center', fontsize=24, fontweight='bold', color='#333333')
    ax.axis('equal')  # Keeps it circular
    return fig


# 5. Streamlit UI Setup
st.set_page_config(page_title="IIEPA", page_icon="🎓", layout="wide")
st.header("IIEPA: Intelligent Interview & Exam Prep Agent")

# Sidebar
with st.sidebar:
    st.image("https://cdn-icons-png.flaticon.com/512/6009/6009864.png", width=100)
    st.title("Settings")
    mode = st.radio("Select Your Goal", ["Job Interview Prep", "Exam Syllabus Prep"])
    st.info("Upload your documents to generate a personalized study plan.")

# Main Layout
st.subheader("Upload Your Documents")
uploaded_file = st.file_uploader("Upload your Resume or Syllabus (PDF)", type=["pdf"])

job_description = ""
if mode == "Job Interview Prep":
    job_description = st.text_area("Paste the Job Description (JD) here:", height=150)

submit = st.button("Generate Prep Plan")

# 6. The Logic
if submit:
    if uploaded_file is not None:
        with st.spinner("Analyzing your document & calculating readiness..."):
            # Extract Text
            pdf_text = get_pdf_text(uploaded_file)

            # Define Prompts (Updated to ask for Percentage)
            if mode == "Job Interview Prep":
                input_prompt = f"""
                Act as an expert Technical Recruiter.
                Here is the candidate's resume: {pdf_text}
                Here is the Job Description: {job_description}

                I want you to provide the output in this EXACT format:
                Match Percentage: [Insert a number between 0-100]%

                1. **Interview Questions:** (List 5 technical questions)
                2. **Behavioral Questions:** (List 3 behavioral questions)
                3. **Missing Skills:** (What is missing in the resume?)
                4. **Study Plan:** (A quick 3-day crash course)
                """
            else:  # Exam Prep Mode
                input_prompt = f"""
                Act as an expert Exam Strategist.
                Here is the syllabus: {pdf_text}

                I want you to provide the output in this EXACT format:
                Syllabus Complexity Score: [Insert a number between 0-100]%

                1. **Study Schedule:** (A 4-week plan)
                2. **High Weightage Topics:** (List top 5 topics)
                3. **Practice Questions:** (5 sample questions)
                """

            # Get Response
            response = get_gemini_response(input_prompt, "Analyze this context.")

            # Try to extract percentage for the chart
            match = re.search(r"(Match Percentage|Syllabus Complexity Score)[:\s]*(\d+)%", response)

            # Display Results
            st.markdown("---")
            if match:
                percent_value = int(match.group(2))

                # Columns: Chart on Left, Text on Right
                col1, col2 = st.columns([1, 2])

                with col1:
                    st.write(f"### {mode} Score")
                    st.pyplot(plot_donut_chart(percent_value))

                with col2:
                    st.write(response)
            else:
                # If regex fails, just show text
                st.write(response)

    else:
        st.warning("Please upload a PDF document first.")