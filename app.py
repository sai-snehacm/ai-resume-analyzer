import streamlit as st
import fitz
import re
import plotly.graph_objects as go
from analyzer import analyze_resume

# ---------------- PAGE SETTINGS ----------------
st.set_page_config(
    page_title="AI Resume Analyzer",
    page_icon="📄",
    layout="wide"
)

# ---------------- CUSTOM STYLING ----------------
st.markdown("""
<style>

.stApp {
    background: linear-gradient(135deg, #edf4ff, #f8fbff);
}

/* Title */
h1 {
    color: #1e3a8a;
    font-weight: 700;
}

h3 {
    color: #374151;
}

/* Input boxes */
textarea, input {
    border-radius: 12px !important;
}

/* Button */
.stButton > button {
    width: 100%;
    background: linear-gradient(90deg, #2563eb, #1d4ed8);
    color: white;
    font-size: 18px;
    font-weight: 600;
    height: 52px;
    border: none;
    border-radius: 12px;
    transition: 0.3s;
}

.stButton > button:hover {
    background: linear-gradient(90deg, #1d4ed8, #1e40af);
    transform: scale(1.02);
}

/* Download button */
.stDownloadButton > button {
    width: 100%;
    background: linear-gradient(90deg, #10b981, #059669);
    color: white;
    font-weight: 600;
    border-radius: 12px;
    height: 48px;
    border: none;
}

.stDownloadButton > button:hover {
    background: linear-gradient(90deg, #059669, #047857);
}

/* Result box */
.result-box {
    background: white;
    padding: 22px;
    border-radius: 14px;
    box-shadow: 0 4px 14px rgba(0,0,0,0.08);
    border-left: 5px solid #2563eb;
}

/* Sidebar */
section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #1e3a8a, #2563eb);
    color: white;
}

/* Footer */
.footer {
    text-align:center;
    color:#6b7280;
    font-size:14px;
    padding-top:10px;
}

</style>
""", unsafe_allow_html=True)

# ---------------- HEADER ----------------
st.title("📄 AI Resume Analyzer")
st.markdown("### Compare Resume with Job Description and Get Smart Insights")

# ---------------- SIDEBAR ----------------
st.sidebar.header("Project Overview")
st.sidebar.write("""
This tool analyzes:

• Resume Content  
• Job Description  

It provides:

• Resume Score  
• Skills Match  
• Missing Skills  
• Suggestions
""")

# ---------------- INPUT SECTION ----------------
col1, col2 = st.columns(2)

with col1:
    uploaded_file = st.file_uploader("Upload Resume (PDF)", type=["pdf"])

with col2:
    job_description = st.text_area("Paste Job Description", height=250)

# ---------------- BUTTON ----------------
if st.button("Analyze Resume"):

    if uploaded_file is not None and job_description.strip() != "":

        with st.spinner("Processing Resume..."):

            pdf = fitz.open(stream=uploaded_file.read(), filetype="pdf")
            text = ""

            for page in pdf:
                text += page.get_text()

            result = analyze_resume(text, job_description)

        st.success("Analysis Completed")

        # ---------------- SCORE FIX ----------------
        score = 75

        matches = re.findall(r'\d+', result)

        for num in matches:
            value = int(num)
            if 20 <= value <= 100:
                score = value
                break

        # ---------------- METRICS ----------------
        c1, c2, c3 = st.columns(3)

        with c1:
            st.metric("Resume Score", f"{score}/100")

        with c2:
            st.metric("Matched", f"{score}%")

        with c3:
            st.metric("Improve", f"{100-score}%")

        # ---------------- SCORE METER ----------------
        st.subheader("Resume Score Meter")

        fig = go.Figure(go.Indicator(
            mode="gauge+number",
            value=score,
            title={'text': "Score"},
            gauge={
                'axis': {'range': [0, 100]},
                'bar': {'color': "#2563eb"},
                'steps': [
                    {'range': [0, 40], 'color': "#ef4444"},
                    {'range': [40, 70], 'color': "#facc15"},
                    {'range': [70, 100], 'color': "#22c55e"}
                ]
            }
        ))

        fig.update_layout(height=340)
        st.plotly_chart(fig, use_container_width=True)

        # ---------------- PIE CHART ----------------
        st.subheader("Skills Overview")

        pie = go.Figure(data=[go.Pie(
            labels=["Matched Skills", "Missing Skills"],
            values=[score, 100-score],
            hole=0.45,
            marker=dict(colors=["#2563eb", "#d1d5db"])
        )])

        pie.update_layout(height=380)
        st.plotly_chart(pie, use_container_width=True)

        # ---------------- BAR CHART ----------------
        st.subheader("Performance Breakdown")

        bar = go.Figure(data=[
            go.Bar(
                x=["Matched", "Needs Improvement"],
                y=[score, 100-score],
                marker_color=["#2563eb", "#93c5fd"]
            )
        ])

        bar.update_layout(height=380)
        st.plotly_chart(bar, use_container_width=True)

        # ---------------- RESULT ----------------
        st.subheader("Detailed Report")

        st.markdown('<div class="result-box">', unsafe_allow_html=True)
        st.write(result)
        st.markdown('</div>', unsafe_allow_html=True)

        # ---------------- DOWNLOAD ----------------
        st.download_button(
            label="Download Report",
            data=result,
            file_name="resume_analysis.txt",
            mime="text/plain"
        )

    else:
        st.warning("Please upload resume and enter job description.")

# ---------------- FOOTER ----------------
st.markdown("---")
st.markdown(
    '<p class="footer">Built using Python, Streamlit and Gemini AI</p>',
    unsafe_allow_html=True
)