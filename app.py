from hashlib import sha256

import streamlit as st

from engine import AnalysisError, final_score, parse_job_description, parse_resume, read_resume
from scoring import CATEGORY_LABELS


def analyze(upload, job_descriptions):
    """Parse each uploaded resume once and compare it with the submitted jobs."""
    text = read_resume(upload)
    resume_id = sha256(upload.getbuffer()).hexdigest()
    if st.session_state.get("resume_id") != resume_id:
        st.session_state.parsed_resume = parse_resume(text)
        st.session_state.resume_id = resume_id
    resume = st.session_state.parsed_resume

    reports, errors = [], []
    for number, description in enumerate(job_descriptions, start=1):
        try:
            job = parse_job_description(description)
            result = final_score(job, resume, text)
        except AnalysisError as error:
            errors.append(f"Job description {number}: {error}")
            continue
        reports.append((job, result))
    return reports, errors


def show_result(result):
    st.metric("JD Match Score", f"{result.score:g} / 100")

    columns = st.columns(4)
    for column, (category, label) in zip(columns, CATEGORY_LABELS.items()):
        with column:
            score = getattr(result.categories, category)
            st.metric(label, "N/A" if score is None else f"{score:g}%")
            if score is not None:
                st.progress(score / 100, text=label)

    st.subheader("Requirement breakdown")
    st.caption("“Not evidenced” means the resume did not demonstrate the requirement.")
    for category, label in CATEGORY_LABELS.items():
        matches = [match for match in result.matches if match.category == category]
        if matches:
            with st.expander(label, expanded=category == "required"):
                for match in matches:
                    st.text(f"{match.requirement} · {match.status.capitalize()}")
                    if match.evidence:
                        st.text(f"Evidence: “{match.evidence}”")
                    st.text(match.explanation)
                    st.divider()

    st.subheader("Resume suggestions")
    for number, suggestion in enumerate(result.recommendations, start=1):
        st.text(f"{number}. {suggestion}")


st.set_page_config(page_title="ResumeIQ")
st.title("ResumeIQ")
st.write("Compare your resume with a job description and see the evidence behind your match score.")
st.caption("Resume and job description text are sent to the Groq API when you analyze.")

upload = st.file_uploader("Resume (PDF or DOCX)", type=["pdf", "docx"], max_upload_size=5)

job_count = st.number_input("Number of job descriptions", min_value=1, max_value=5, value=1)
descriptions = [
    st.text_area(f"Job description {number}", height=160, key=f"job_{number}")
    for number in range(1, job_count + 1)
]

# Hide analysis whenever the inputs change, while keeping reports on unrelated reruns.
inputs = (upload.file_id if upload else None, tuple(descriptions))
if st.session_state.get("analysis_inputs") != inputs:
    st.session_state.pop("reports", None)
    st.session_state.pop("analysis_errors", None)
if upload is None or (st.session_state.get("analysis_inputs") or (None,))[0] != inputs[0]:
    st.session_state.pop("parsed_resume", None)
    st.session_state.pop("resume_id", None)
st.session_state.analysis_inputs = inputs

if st.button("Analyze", type="primary"):
    st.session_state.pop("reports", None)
    st.session_state.pop("analysis_errors", None)
    if upload is None:
        st.error("Upload your resume first.")
    elif not all(description.strip() for description in descriptions):
        st.error("Fill in each job description before analyzing.")
    else:
        with st.spinner("Reading your resume and checking job requirements…"):
            try:
                reports, errors = analyze(upload, descriptions)
                st.session_state.reports = reports
                st.session_state.analysis_errors = errors
            except AnalysisError as error:
                st.error(str(error))

for error in st.session_state.get("analysis_errors", []):
    st.error(error)

reports = st.session_state.get("reports", [])
if reports:
    selected = 0
    if len(reports) > 1:
        st.subheader("Compare jobs")
        rows = []
        for job, result in reports:
            required = [match for match in result.matches if match.category == "required"]
            gaps = [match.requirement for match in required if match.status != "matched"]
            rows.append({
                "Job role": job.role,
                "JD Match Score": result.score,
                "Required skills matched": f"{sum(match.status == 'matched' for match in required)}/{len(required)}",
                "Important skill gaps": ", ".join(gaps) or "—",
            })
        st.dataframe(rows, hide_index=True)
        selected = st.selectbox(
            "View detailed report",
            options=range(len(reports)),
            format_func=lambda index: f"{index + 1}. {reports[index][0].role}",
        )
    job, result = reports[selected]
    st.header(job.role)
    show_result(result)
