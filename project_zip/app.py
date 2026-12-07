import streamlit as st
import json

from analyzer import analyze_bug
from file_utils import extract_file_content
from pdf_report import generate_pdf


# ==================================================
# PAGE CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="BugLens | AI Bug Analyzer",
    page_icon="🐞",
    layout="wide",
    initial_sidebar_state="collapsed",
)


# ==================================================
# CUSTOM UI THEME
# ==================================================

st.markdown(
    """
    <style>
    .stApp {
        background: #0E1420;
        color: #F3F4F6;
        font-family: 'Inter', 'Segoe UI', sans-serif;
    }

    .block-container {
        max-width: 1500px;
        padding-top: 2rem;
        padding-bottom: 3rem;
    }

    #MainMenu, footer, header {
        visibility: hidden;
    }

    h1, h2, h3, h4 {
        color: #F3F4F6 !important;
        letter-spacing: -0.5px;
    }

    p, label, .stCaption {
        color: #CBD0DA;
    }

    .main-heading {
        font-size: 40px;
        font-weight: 800;
        letter-spacing: -1.5px;
        color: #F3F4F6;
        margin-bottom: 4px;
    }

    .brand-accent {
        color: #F06472;
    }

    .subtitle {
        color: #A1A1AA;
        font-size: 15px;
        line-height: 1.7;
    }

    .section-heading {
        font-size: 21px;
        font-weight: 700;
        color: #F3F4F6;
        margin-bottom: 5px;
    }

    .section-description {
        font-size: 13px;
        color: #929BAA;
        margin-bottom: 18px;
        line-height: 1.6;
    }

    div[data-testid="stVerticalBlockBorderWrapper"] {
        background: #171F2D;
        border: 1px solid #293448;
        border-radius: 14px;
    }

    .stTextArea textarea {
        background: #111A28 !important;
        color: #F3F4F6 !important;
        border: 1px solid #344155 !important;
        border-radius: 10px !important;
        font-size: 14px !important;
        line-height: 1.65 !important;
    }

    .stTextArea textarea:focus {
        border-color: #F06472 !important;
        box-shadow: 0 0 0 1px #F06472 !important;
    }

    div[data-testid="stFileUploader"] {
        background: #111A28;
        border: 1px dashed #46536A;
        border-radius: 12px;
        padding: 10px;
    }

    .stButton > button[kind="primary"] {
        background: #F06472;
        color: white;
        border: none;
        border-radius: 10px;
        min-height: 48px;
        font-size: 15px;
        font-weight: 700;
        transition: all 0.2s ease;
    }

    .stButton > button[kind="primary"]:hover {
        background: #DF5262;
        border: none;
        transform: translateY(-1px);
        box-shadow: 0 5px 18px rgba(240, 100, 114, 0.2);
    }

    .stDownloadButton > button {
        background: #202B3B;
        color: #F3F4F6;
        border: 1px solid #46536A;
        border-radius: 9px;
        min-height: 44px;
        font-weight: 600;
    }

    .stDownloadButton > button:hover {
        background: #29384C;
        border-color: #F06472;
        color: white;
    }

    div[data-testid="stMetric"] {
        background: #171F2D;
        border: 1px solid #293448;
        border-radius: 12px;
        padding: 12px;
    }

    div[data-testid="stMetricLabel"] {
        color: #A1A1AA;
        font-size: 12px;
    }

    div[data-testid="stMetricValue"] {
        color: #F3F4F6;
        font-size: 20px;
        font-weight: 750;
    }

    div[data-testid="stExpander"] {
        background: #171F2D;
        border: 1px solid #293448;
        border-radius: 10px;
        margin-bottom: 8px;
    }

    hr {
        border-color: #293448;
        margin-top: 22px;
        margin-bottom: 22px;
    }

    .eyebrow {
        color: #F06472;
        font-size: 11px;
        font-weight: 750;
        letter-spacing: 2px;
    }

    .footer-text {
        text-align: center;
        color: #737E90;
        font-size: 12px;
        padding-top: 24px;
    }

    .result-placeholder {
        background: #171F2D;
        border: 1px dashed #344155;
        border-radius: 14px;
        padding: 28px 20px;
        text-align: center;
        color: #929BAA;
        margin-top: 8px;
    }

    @media (max-width: 900px) {
        .main-heading {
            font-size: 34px;
        }
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# ==================================================
# HEADER
# ==================================================

st.markdown(
    """
    <div style="margin-bottom: 24px;">
        <div class="eyebrow">AI-POWERED DEVELOPER TOOL</div>
        <div class="main-heading">🐞 Bug<span class="brand-accent">Lens</span></div>
        <div class="subtitle">
            Turn complex bug reports into clear, actionable debugging insights.
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)


# Keep the most recent analysis available across Streamlit reruns.
if "analysis" not in st.session_state:
    st.session_state.analysis = None


# ==================================================
# TWO-COLUMN WORKSPACE
# LEFT: INPUTS | RIGHT: ANALYSIS REPORT
# ==================================================

left_col, right_col = st.columns([0.9, 1.1], gap="large")


# --------------------------------------------------
# LEFT COLUMN — PROBLEM DESCRIPTION AND FILE UPLOAD
# --------------------------------------------------

with left_col:
    st.markdown(
        """
        <div class="section-heading">Report an issue</div>
        <div class="section-description">
            Describe the problem and attach technical context for a more accurate analysis.
        </div>
        """,
        unsafe_allow_html=True,
    )

    with st.container(border=True):
        bug_report = st.text_area(
            "Describe the issue",
            height=110,
            max_chars=10000,
            placeholder=(
                "Example: The application crashes when multiple users "
                "attempt to log in simultaneously. The server returns "
                "a 500 Internal Server Error..."
            ),
            help=(
                "Include error messages, expected behaviour, actual "
                "behaviour and steps to reproduce."
            ),
            key="bug_report_input",
        )

        st.markdown("**Supporting files**")
        st.caption(
            "Attach logs, source code or technical documentation to give the AI "
            "additional context."
        )

        uploaded_files = st.file_uploader(
            "Upload logs, source code or documentation",
            type=[
                "txt",
                "log",
                "py",
                "json",
                "yaml",
                "yml",
                "sql",
                "pdf",
                "docx",
            ],
            accept_multiple_files=True,
            help="You can upload multiple supported files in one go.",
            key="bug_file_input",
        )

        file_context_parts = []
        file_names = []
        file_errors = []
        any_file_truncated = False

        if uploaded_files:
            st.caption(f"{len(uploaded_files)} file(s) selected")

            for uploaded_file in uploaded_files:
                try:
                    extracted = extract_file_content(uploaded_file)
                    extracted_content = extracted["content"]
                    extracted_name = extracted["filename"]

                    file_names.append(extracted_name)
                    file_context_parts.append(
                        f"\\n\\n===== FILE: {extracted_name} =====\\n"
                        f"{extracted_content}"
                    )

                    st.success(
                        f"{extracted_name} "
                        f"({len(extracted_content):,} characters extracted)"
                    )

                    if extracted.get("was_truncated"):
                        any_file_truncated = True

                    with st.expander(f"Preview: {extracted_name}"):
                        st.code(extracted_content[:3000], language="text")
                        if len(extracted_content) > 3000:
                            st.caption("Preview limited to 3,000 characters.")

                except Exception as error:
                    file_errors.append(f"{uploaded_file.name}: {error}")
                    st.error(f"Could not process {uploaded_file.name}: {error}")

            if any_file_truncated:
                st.warning(
                    "One or more files were truncated by the file extraction "
                    "utility. Only the extracted content shown in the previews "
                    "will be included in the analysis."
                )

        file_context = (
            "\\n".join(file_context_parts) if file_context_parts else None
        )
        file_name = file_names

        st.caption(
            "Supported: TXT, LOG, PY, JSON, YAML, SQL, PDF and DOCX. "
            "You can select multiple files. Do not upload confidential "
            "information or credentials."
        )

        analyze_clicked = st.button(
            "🔍  Analyze Bug Report",
            type="primary",
            use_container_width=True,
        )

    if analyze_clicked:
        if len(bug_report.strip()) < 20:
            st.warning(
                "Please enter a detailed bug description of at least 20 characters."
            )
        elif file_errors:
            st.error(
                "One or more files could not be processed. Remove the affected "
                "file(s) and try again."
            )
        else:
            try:
                with st.spinner("BugLens AI is examining your report..."):
                    result = analyze_bug(
                        bug_report=bug_report,
                        additional_context=file_context,
                    )

                    st.session_state.analysis = result
                    st.session_state.report = bug_report
                    st.session_state.file_names = file_name
                    st.session_state.file_context = file_context

                st.success("Analysis completed. Your report is displayed on the right.")
            except Exception as error:
                st.error(f"Analysis failed: {error}")


# --------------------------------------------------
# RIGHT COLUMN — ANALYSIS REPORT AND EXPORTS
# --------------------------------------------------

with right_col:
    st.markdown(
        """
        <div class="eyebrow">ANALYSIS OVERVIEW</div>
        <div class="section-heading">Your debugging report</div>
        <div class="section-description">
            Review the AI-generated findings and export the report from this panel.
        </div>
        """,
        unsafe_allow_html=True,
    )

    if st.session_state.analysis is None:
        st.markdown(
            """
            <div class="result-placeholder">
                <div style="font-size: 34px; margin-bottom: 10px;">🐞</div>
                <div style="font-size: 17px; font-weight: 700; color: #F3F4F6;">
                    Your analysis will appear here
                </div>
                <div style="font-size: 13px; line-height: 1.6; margin-top: 8px;">
                    Describe the issue on the left, optionally attach a supporting
                    file, and select <b>Analyze Bug Report</b>.
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    else:
        result = st.session_state.analysis

        st.markdown(f"### {result.title}")

        if st.session_state.get("file_names"):
            st.caption(
                "Supporting files included: "
                + ", ".join(st.session_state.file_names)
            )

        # Metrics are arranged in two rows to remain readable in the report column.
        metric_row_1 = st.columns(2)
        metric_row_2 = st.columns(2)

        with metric_row_1[0]:
            st.metric("Category", result.category)
        with metric_row_1[1]:
            st.metric("Severity", result.severity)

        with metric_row_2[0]:
            st.metric("Priority", result.priority)
        with metric_row_2[1]:
            st.metric("Confidence", f"{result.confidence}/5")

        st.markdown("### Bug Summary")
        with st.container(border=True):
            st.write(result.summary)

        with st.expander("🔎  Possible Root Causes", expanded=True):
            for item in result.root_cause_hypotheses:
                st.markdown(f"- {item}")

        with st.expander("🔁  Reproduction Steps"):
            for index, item in enumerate(result.reproduction_steps, 1):
                st.markdown(f"**{index}.** {item}")

        with st.expander("🛠️  Debugging Suggestions"):
            for item in result.debugging_suggestions:
                st.markdown(f"- {item}")

        with st.expander("❓  Missing Information"):
            for item in result.missing_information:
                st.markdown(f"- {item}")

        st.info(
            "AI-generated insights are suggestions, not confirmed diagnoses. "
            "Verify findings before changing production code."
        )

        st.markdown("#### Export report")

        report_data = {
            "bug_report": st.session_state.report,
            "supporting_files": st.session_state.get("file_names", []),
            "analysis": result.model_dump(),
        }

        pdf_data = generate_pdf(
            bug_report=st.session_state.report,
            analysis=result,
        )

        export_col_1, export_col_2 = st.columns(2)

        with export_col_1:
            st.download_button(
                "📄  Download PDF",
                data=pdf_data,
                file_name="BugLens_Analysis_Report.pdf",
                mime="application/pdf",
                use_container_width=True,
            )

        with export_col_2:
            st.download_button(
                "📥  Download JSON",
                data=json.dumps(
                    report_data,
                    indent=4,
                    ensure_ascii=False,
                ),
                file_name="BugLens_Analysis.json",
                mime="application/json",
                use_container_width=True,
            )


# ==================================================
# FOOTER
# ==================================================

st.markdown(
    """
    <div class="footer-text">
        BUGLENS &nbsp; • &nbsp; AI-POWERED BUG ANALYSIS
        <br><br>
        Built to make debugging smarter.
    </div>
    """,
    unsafe_allow_html=True,
)
