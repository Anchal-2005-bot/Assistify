import streamlit as st
import plotly.graph_objects as go
from dotenv import load_dotenv
load_dotenv()

from resume_parser import extract_text_from_pdf, ResumeParsingError
from analyzer import analyze_resume, AnalyzerError

st.title("Assistify: AI Resume Analyzer")
uploaded_file = st.file_uploader("Upload PDF", type=["pdf"])
job_description = st.text_area("Job Description (Optional)")

if st.button("Analyze Resume"):
    if uploaded_file is None:
        st.error("⚠ Please upload a resume PDF first.")
    else:
        try:
            resume_text = extract_text_from_pdf(uploaded_file)
            st.success("Resume text extracted successfully!")
            with st.expander("Preview extracted text"):
                st.text(resume_text[:1500])

            with st.spinner("Analyzing with Gemini..."):
                result = analyze_resume(resume_text, job_description)

            st.divider()
            st.subheader("📊 Dashboard")

            col1, col2 = st.columns(2)

            with col1:
                fig_resume = go.Figure(go.Indicator(
                    mode="gauge+number",
                    value=result['resume_score'],
                    title={"text": "Resume Score"},
                    gauge={"axis": {"range": [0, 100]}, "bar": {"color": "#4CAF50"}},
                ))
                fig_resume.update_layout(height=280, margin=dict(l=20, r=20, t=40, b=20))
                st.plotly_chart(fig_resume, use_container_width=True)

            with col2:
                if result.get("job_match_score") is not None:
                    fig_match = go.Figure(go.Indicator(
                        mode="gauge+number",
                        value=result['job_match_score'],
                        title={"text": "Job Match Score"},
                        gauge={"axis": {"range": [0, 100]}, "bar": {"color": "#2196F3"}},
                    ))
                    fig_match.update_layout(height=280, margin=dict(l=20, r=20, t=40, b=20))
                    st.plotly_chart(fig_match, use_container_width=True)
                else:
                    st.info("Add a job description above to see a Job Match Score gauge.")

            st.subheader("🛠 Skills Found")
            skills = (result.get("technical_skills") or []) + (result.get("soft_skills") or [])
            st.write(", ".join(f"✅ {s}" for s in skills))

            st.subheader("❗ Missing Skills")
            st.write(", ".join(f"⚠️ {s}" for s in result.get("missing_skills", [])))

            col_s, col_w = st.columns(2)
            with col_s:
                st.subheader("💪 Strengths")
                for item in result.get("strengths", []):
                    st.markdown(f"- {item}")
            with col_w:
                st.subheader("📉 Weaknesses")
                for item in result.get("weaknesses", []):
                    st.markdown(f"- {item}")

            st.subheader("💡 Suggestions")
            for i, s in enumerate(result.get("improvement_suggestions", []), 1):
                st.markdown(f"{i}. {s}")

            st.subheader("🤖 ATS Recommendations")
            for item in result.get("ats_suggestions", []):
                st.markdown(f"- {item}")

        except ResumeParsingError as e:
            st.error(f"⚠ {e}")
        except AnalyzerError as e:
            st.error(f"⚠ {e}")