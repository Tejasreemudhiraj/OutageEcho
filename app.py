
import asyncio
import os
from concurrent.futures import ThreadPoolExecutor

import streamlit as st
from dotenv import load_dotenv
from hindsight_client import Hindsight

load_dotenv()

st.set_page_config(
    page_title="OutageEcho",
    page_icon="🛰️",
    layout="wide",
    initial_sidebar_state="expanded"
)


# =====================================================
# CONFIGURATION
# =====================================================

def get_setting(name, default=""):
    try:
        return st.secrets.get(name, os.getenv(name, default))
    except Exception:
        return os.getenv(name, default)


api_key = get_setting("HINDSIGHT_API_KEY")
base_url = get_setting("HINDSIGHT_BASE_URL", "https://api.hindsight.ai")
bank_id = get_setting("HINDSIGHT_BANK_ID", "outageecho-incidents")


# =====================================================
# HINDSIGHT ASYNC CONNECTION
# =====================================================

def run_hindsight(operation, **kwargs):
    def worker():
        async def task():
            client = Hindsight(
                base_url=base_url,
                api_key=api_key
            )
            try:
                method = getattr(client, f"a{operation}")
                return await method(**kwargs)
            finally:
                await client.aclose()

        return asyncio.run(task())

    with ThreadPoolExecutor(max_workers=1) as executor:
        return executor.submit(worker).result()


# =====================================================
# SESSION STATE
# =====================================================

defaults = {
    "incident_record": None,
    "recall_results": None,
    "analysis_result": None,
    "history_results": None,
    "connection_ok": False
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value


# =====================================================
# PROFESSIONAL DESIGN SYSTEM
# =====================================================

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=IBM+Plex+Mono:wght@400;500&display=swap');

:root {
    --bg: #0B1220;
    --sidebar: #0E1726;
    --surface: #152338;
    --border: #293A50;
    --text: #EAF0F7;
    --muted: #92A1B5;
    --teal: #36B8B0;
    --gold: #D6AD62;
}

.stApp {
    background:
        radial-gradient(ellipse at 80% 0%, rgba(54,184,176,.07), transparent 35%),
        #0B1220;
    color: var(--text);
    font-family: 'DM Sans', sans-serif;
}

html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
}

.block-container {
    max-width: 1450px;
    padding-top: 2rem;
    padding-bottom: 3rem;
}

[data-testid="stSidebar"] {
    background: #0E1726;
    border-right: 1px solid #293A50;
}

h1, h2, h3, h4 {
    color: #EAF0F7 !important;
    font-weight: 700 !important;
    letter-spacing: -.6px;
}

p {
    color: #B7C3D3;
}

/* SIDEBAR */

.brand {
    font-size: 25px;
    font-weight: 800;
    letter-spacing: -1px;
    color: #F2F5FA;
}

.brand span {
    color: #36B8B0;
}

.brand-caption {
    font-family: 'IBM Plex Mono', monospace;
    font-size: 9px;
    letter-spacing: 2px;
    color: #8494AA;
    margin-top: 5px;
}

.sidebar-label {
    font-family: 'IBM Plex Mono', monospace;
    font-size: 10px;
    letter-spacing: 1.5px;
    color: #8B9BB0;
    margin-bottom: 10px;
}

.sidebar-bank {
    background: #152338;
    border: 1px solid #293A50;
    padding: 14px;
    border-radius: 10px;
    margin-top: 12px;
}

.sidebar-bank-value {
    color: #D6AD62;
    font-size: 12px;
    font-weight: 700;
    margin-top: 6px;
    overflow-wrap: anywhere;
}

/* HERO */

.hero {
    background: linear-gradient(115deg, #172B40, #142438 65%, #202B3B);
    border: 1px solid #34495F;
    border-radius: 17px;
    padding: 38px 40px;
    position: relative;
    overflow: hidden;
    margin-bottom: 25px;
}

.hero:after {
    content: "";
    position: absolute;
    right: -100px;
    top: -180px;
    width: 350px;
    height: 350px;
    border: 1px solid rgba(214,173,98,.15);
    border-radius: 50%;
    box-shadow:
        0 0 0 35px rgba(214,173,98,.025),
        0 0 0 75px rgba(54,184,176,.025);
    pointer-events: none;
}

.hero-kicker {
    color: #D6AD62;
    font-family: 'IBM Plex Mono', monospace;
    font-size: 10px;
    letter-spacing: 2px;
    margin-bottom: 18px;
}

.hero-title {
    font-size: clamp(32px, 4vw, 49px);
    font-weight: 800;
    letter-spacing: -2px;
    line-height: 1.15;
    color: #F4F7FC;
    margin-bottom: 16px;
}

.hero-title span {
    color: #50C7BE;
}

.hero-description {
    color: #B4C1D0;
    font-size: 14px;
    line-height: 1.8;
    max-width: 680px;
}

.hero-tag {
    display: inline-block;
    padding: 8px 13px;
    margin-top: 22px;
    background: rgba(214,173,98,.08);
    border: 1px solid rgba(214,173,98,.35);
    border-radius: 6px;
    color: #E3C47F;
    font-family: 'IBM Plex Mono', monospace;
    font-size: 10px;
    letter-spacing: 1px;
}

/* DASHBOARD CARDS */

.metric-card {
    background: linear-gradient(145deg, #17263A, #121E2E);
    border: 1px solid #293A50;
    border-radius: 13px;
    padding: 20px;
    min-height: 120px;
}

.metric-top {
    display: flex;
    justify-content: space-between;
    margin-bottom: 19px;
}

.metric-label {
    color: #91A0B5;
    font-size: 10px;
    letter-spacing: 1.1px;
    text-transform: uppercase;
}

.metric-icon {
    color: #D6AD62;
    font-size: 17px;
}

.metric-value {
    color: #F0F4FA;
    font-size: 18px;
    font-weight: 700;
}

.metric-sub {
    color: #8797AC;
    font-size: 10px;
    margin-top: 6px;
}

/* SECTION HEADINGS */

.section-heading {
    display: flex;
    align-items: center;
    gap: 13px;
    margin: 28px 0 18px;
}

.section-index {
    background: rgba(214,173,98,.08);
    border: 1px solid rgba(214,173,98,.3);
    color: #E3C47F;
    border-radius: 7px;
    padding: 8px 11px;
    font-family: 'IBM Plex Mono', monospace;
    font-size: 11px;
}

.section-name {
    color: #EAF0F7;
    font-size: 19px;
    font-weight: 700;
}

.section-subtitle {
    color: #8797AC;
    font-size: 11px;
    margin-top: 3px;
}

/* INPUTS */

.stTextInput label,
.stTextArea label,
.stSelectbox label {
    color: #C3CEDC !important;
    font-size: 12px !important;
    font-weight: 600 !important;
}

.stTextInput input,
.stTextArea textarea,
.stSelectbox div[data-baseweb="select"] {
    background: #101B2B !important;
    color: #EAF0F7 !important;
    border: 1px solid #304157 !important;
    border-radius: 8px !important;
}

.stTextInput input:focus,
.stTextArea textarea:focus {
    border-color: #36B8B0 !important;
    box-shadow: 0 0 0 1px #36B8B0 !important;
}

[data-testid="stForm"] {
    background: #121E2F;
    border: 1px solid #293A50;
    border-radius: 14px;
    padding: 22px;
}

[data-testid="stExpander"] {
    background: #121E2F;
    border: 1px solid #293A50;
    border-radius: 10px;
}

/* BUTTONS */

.stButton button,
.stFormSubmitButton button {
    background: #247F7B;
    color: white;
    border: 1px solid #36B8B0;
    border-radius: 8px;
    min-height: 43px;
    font-weight: 700;
    font-size: 12px;
    transition: .2s ease;
}

.stButton button:hover,
.stFormSubmitButton button:hover {
    background: #2B9992;
    border-color: #D6AD62;
    color: white;
    box-shadow: 0 5px 18px rgba(54,184,176,.12);
}

/* TABS */

.stTabs [data-baseweb="tab-list"] {
    background: #121E2F;
    border: 1px solid #293A50;
    border-radius: 10px;
    padding: 5px;
    gap: 5px;
}

.stTabs [data-baseweb="tab"] {
    color: #A1AEC0;
    border-radius: 7px;
    font-size: 12px;
    font-weight: 700;
}

.stTabs [aria-selected="true"] {
    background: #20364A !important;
    color: #69CEC6 !important;
}

/* RESULTS */

.result-card {
    background: #142236;
    border: 1px solid #30445A;
    border-left: 3px solid #36B8B0;
    border-radius: 9px;
    padding: 17px 19px;
    margin: 12px 0;
    color: #D6E0ED;
    font-size: 13px;
    line-height: 1.8;
    overflow-wrap: anywhere;
}

/* FOOTER */

.footer {
    border-top: 1px solid #293A50;
    margin-top: 45px;
    padding-top: 18px;
    color: #8292A8;
    font-size: 11px;
    line-height: 1.9;
}

.footer strong {
    color: #D6AD62;
}

hr {
    border-color: #293A50;
}
</style>
""", unsafe_allow_html=True)


# =====================================================
# SIDEBAR AND CONNECTION
# =====================================================

with st.sidebar:

    st.markdown("""
    <div style="padding:8px 0 23px">
        <div class="brand">◈ Outage<span>Echo</span></div>
        <div class="brand-caption">INCIDENT INTELLIGENCE PLATFORM</div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("---")

    st.markdown(
        '<div class="sidebar-label">SYSTEM CONNECTION</div>',
        unsafe_allow_html=True
    )

    if not api_key:
        st.session_state.connection_ok = False
        st.error("Hindsight API key not configured.")
        st.caption("Add HINDSIGHT_API_KEY to Streamlit secrets.")

    else:
        try:
            with st.spinner("Verifying connection..."):
                run_hindsight("get_version")

            st.session_state.connection_ok = True
            st.success("Hindsight connection verified!")

        except Exception as e:
            st.session_state.connection_ok = False
            st.error("Connection failed.")
            st.caption(str(e))

    st.markdown(f"""
    <div class="sidebar-bank">
        <div class="sidebar-label">ACTIVE MEMORY BANK</div>
        <div class="sidebar-bank-value">{bank_id}</div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("---")

    st.markdown(
        '<div class="sidebar-label">WORKSPACE MODULES</div>',
        unsafe_allow_html=True
    )

    st.markdown("""
    <div style="color:#B5C2D2;font-size:12px;line-height:3">
        ◈ &nbsp; Incident Recording<br>
        ◈ &nbsp; Memory Retrieval<br>
        ◈ &nbsp; AI Investigation<br>
        ◈ &nbsp; Incident History
    </div>
    """, unsafe_allow_html=True)

    st.markdown("---")

    st.markdown("""
    <div style="color:#8292A8;font-size:10px;line-height:2">
        <b style="color:#D6AD62">OUTAGEECHO</b><br>
        Every incident leaves an echo.
    </div>
    """, unsafe_allow_html=True)


# =====================================================
# HERO - ORIGINAL TAGLINE PRESERVED
# =====================================================

st.html("""
<div class="hero">
    <div class="hero-kicker">
        ◈ &nbsp; INCIDENT INTELLIGENCE PLATFORM
    </div>

    <div class="hero-title">
        Every incident<br>
        leaves an <span>echo.</span>
    </div>

    <div class="hero-description">
        Make the next response smarter.
        Record incidents, retrieve previous experiences,
        and generate investigation insights using Hindsight.
    </div>

    <div class="hero-tag">
        MEMORY-POWERED INCIDENT INTELLIGENCE
    </div>
</div>
""")


# =====================================================
# DASHBOARD OVERVIEW
# =====================================================

connection_html = (
    '<span style="color:#65D1A3">● Connected</span>'
    if st.session_state.connection_ok
    else '<span style="color:#E68A8A">● Disconnected</span>'
)

c1, c2, c3 = st.columns(3)

with c1:
    st.html("""
    <div class="metric-card">
        <div class="metric-top">
            <div class="metric-label">Memory Infrastructure</div>
            <div class="metric-icon">◈</div>
        </div>
        <div class="metric-value">Hindsight AI</div>
        <div class="metric-sub">Organizational memory engine</div>
    </div>
    """)

with c2:
    st.html(f"""
    <div class="metric-card">
        <div class="metric-top">
            <div class="metric-label">Connection Status</div>
            <div class="metric-icon">◎</div>
        </div>
        <div class="metric-value">{connection_html}</div>
        <div class="metric-sub">API connection verification</div>
    </div>
    """)

with c3:
    st.html("""
    <div class="metric-card">
        <div class="metric-top">
            <div class="metric-label">Investigation Engine</div>
            <div class="metric-icon">✧</div>
        </div>
        <div class="metric-value">AI Powered</div>
        <div class="metric-sub">Context-aware incident analysis</div>
    </div>
    """)


# =====================================================
# WORKSPACE
# =====================================================

tab1, tab2, tab3 = st.tabs([
    "◈  Record Incident",
    "⌕  Investigate",
    "◷  Incident History"
])


# =====================================================
# TAB 1 — RECORD INCIDENT
# =====================================================

with tab1:

    st.markdown("""
    <div class="section-heading">
        <div class="section-index">01</div>
        <div>
            <div class="section-name">Incident Registration</div>
            <div class="section-subtitle">
                Document an operational event and preserve its knowledge.
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    with st.form("incident_form", clear_on_submit=False):

        title = st.text_input(
            "Incident title *",
            placeholder="e.g. Payment API service disruption"
        )

        col1, col2 = st.columns(2)

        with col1:
            service = st.text_input(
                "Affected service",
                placeholder="e.g. Payment Gateway"
            )

        with col2:
            severity = st.selectbox(
                "Severity level",
                ["Low", "Medium", "High", "Critical"]
            )

        description = st.text_area(
            "Incident description *",
            placeholder="Describe what happened, symptoms, and service impact...",
            height=125
        )

        with st.expander("Additional investigation details"):

            root_cause = st.text_area(
                "Root cause",
                placeholder="What caused the incident?"
            )

            resolution = st.text_area(
                "Resolution",
                placeholder="How was the incident resolved?"
            )

            prevention = st.text_area(
                "Prevention measures",
                placeholder="What can prevent this incident in the future?"
            )

        submitted = st.form_submit_button(
            "＋  Record Incident in Memory",
            use_container_width=True
        )

    if submitted:

        if not api_key:
            st.error("Configure your Hindsight API key first.")

        elif not title.strip() or not description.strip():
            st.warning("Incident title and description are required.")

        else:

            incident_text = f"""
Incident Title: {title}
Affected Service: {service}
Severity: {severity}
Description: {description}
Root Cause: {root_cause}
Resolution: {resolution}
Prevention: {prevention}
""".strip()

            try:
                with st.spinner("Recording incident in organizational memory..."):

                    run_hindsight(
                        "retain",
                        bank_id=bank_id,
                        content=incident_text
                    )

                st.session_state.incident_record = incident_text

                st.success("Incident successfully recorded!")

                st.markdown("""
                <div class="result-card">
                    <b style="color:#D6AD62">✓ MEMORY CREATED</b><br>
                    This incident has been added to your Hindsight memory bank
                    and can be used in future investigations.
                </div>
                """, unsafe_allow_html=True)

            except Exception as e:
                st.error(f"Unable to record incident: {e}")


# =====================================================
# TAB 2 — INVESTIGATE
# =====================================================

with tab2:

    st.markdown("""
    <div class="section-heading">
        <div class="section-index">02</div>
        <div>
            <div class="section-name">Incident Investigation</div>
            <div class="section-subtitle">
                Use historical knowledge to understand current operational issues.
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    current_incident = st.text_area(
        "Current incident details",
        placeholder="Describe the issue you are investigating...",
        height=145,
        key="investigation_input"
    )

    col1, col2 = st.columns(2)

    with col1:
        find_similar = st.button(
            "⌕  Retrieve Similar Incidents",
            use_container_width=True
        )

    with col2:
        generate_analysis = st.button(
            "✧  Generate Investigation Report",
            use_container_width=True
        )

    if find_similar:

        if not current_incident.strip():
            st.warning("Enter an incident description first.")

        else:
            try:
                with st.spinner("Searching historical incident memories..."):

                    result = run_hindsight(
                        "recall",
                        bank_id=bank_id,
                        query=current_incident,
                        budget="low"
                    )

                st.session_state.recall_results = result

            except Exception as e:
                st.error(f"Memory retrieval failed: {e}")

    if generate_analysis:

        if not current_incident.strip():
            st.warning("Enter an incident description first.")

        else:

            instruction = f"""
Investigate the following incident using the available organizational memory.

CURRENT INCIDENT:
{current_incident}

Prepare a structured investigation report containing:

1. Possible root cause
2. Potential service impact
3. Relevant historical incidents and similarities
4. Previously successful resolutions
5. Recommended investigation steps
6. Recommended recovery actions
7. Long-term prevention measures
8. Uncertainties and missing evidence

Important:
- Base conclusions on available evidence.
- Distinguish confirmed facts from hypotheses.
- Do not invent previous incidents or evidence.
- Do not claim that any action has been executed.
- If memory contains no relevant information, state that clearly.
Important Evidence Rules:

- Treat Hindsight memories as historical records, NOT live system verification.
- Never label a root cause as CONFIRMED unless the current incident evidence directly verifies it.
- Use "Likely Cause" when the explanation is supported by historical similarities but not independently verified.
- Clearly separate confirmed facts, historical observations, hypotheses, and missing evidence.
- Never assume that incidents on different dates are separate incidents unless the records establish this.
- Never invent incident dates, services, resolutions, metrics, or deployment details.
- Recommend recovery actions without claiming they have been executed.
- Do not present historical resolutions as guaranteed solutions for the current incident.
- If evidence is insufficient, explicitly state what needs verification.
- Keep the report concise, structured, and technically accurate.
"""

            try:
                with st.spinner("Generating AI investigation report..."):

                    result = run_hindsight(
                        "reflect",
                        bank_id=bank_id,
                        query=instruction
                    )

                st.session_state.analysis_result = result

            except Exception as e:
                st.error(f"Investigation failed: {e}")

    if st.session_state.recall_results is not None:

        st.markdown("---")
        st.markdown("### ◈ Historical Incident Matches")

        result = st.session_state.recall_results
        memories = getattr(result, "results", None)

        if memories is None:
            st.write(result)

        else:
            import re
            from difflib import SequenceMatcher

            unique_memories = []

            for memory in memories:
                content = getattr(memory, "text", str(memory)).strip()

                if not content:
                    continue

                normalized = " ".join(
                    re.findall(r"[a-z0-9]+", content.lower())
                )

                if not normalized:
                    continue

                duplicate = False

                for existing in unique_memories:
                    existing_normalized = " ".join(
                        re.findall(r"[a-z0-9]+", existing.lower())
                    )

                    similarity = SequenceMatcher(
                        None, normalized, existing_normalized
                    ).ratio()

                    if similarity >= 0.78:
                        duplicate = True
                        break

                if not duplicate:
                    unique_memories.append(content)

            if unique_memories:
                for content in unique_memories[:10]:
                    with st.container(border=True):
                        st.write(content)
            else:
                st.info("No matching incident memories found.")    

            if st.session_state.analysis_result is not None:

                st.markdown("---")
                st.markdown("### ✧ Investigation Report")

                report = st.session_state.analysis_result

                if isinstance(report, dict):
                    report_text = report.get("text", str(report))
                else:
                    report_text = getattr(report, "text", str(report))

                with st.container(border=True):
                    st.markdown(report_text)
                    # =====================================================
# TAB 3 — INCIDENT HISTORY
# =====================================================

with tab3:

    st.markdown("""
    <div class="section-heading">
        <div class="section-index">03</div>
        <div>
            <div class="section-name">Organizational Memory</div>
            <div class="section-subtitle">
                Search and retrieve previously recorded incidents.
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    history_query = st.text_input(
        "Search incident records",
        placeholder="Search by service, error, root cause, or keyword..."
    )

    if st.button("⌕ Search Memory Bank", use_container_width=True):

        if not history_query.strip():
            st.warning("Enter a search term.")

        else:
            try:
                with st.spinner("Searching memory bank..."):
                    result = run_hindsight(
                        "recall",
                        bank_id=bank_id,
                        query=history_query,
                        budget="low"
                    )

                st.session_state.history_results = result

            except Exception as e:
                st.error(f"History search failed: {e}")

    if st.session_state.history_results is not None:

        st.markdown("### ◷ Retrieved Incident Records")

        result = st.session_state.history_results
        memories = getattr(result, "results", None)

        if memories is None:
            st.write(result)

        else:
            for memory in memories:
                content = getattr(memory, "text", str(memory)).strip()

                if content:
                    with st.container(border=True):
                        st.write(content)
# =====================================================
# FOOTER
# =====================================================

st.markdown("""
<div class="footer">
    <strong>◈ OUTAGEECHO</strong>
    &nbsp; | &nbsp; Incident Intelligence Platform<br>
    Every incident leaves an echo. Make the next response smarter.<br>
    <span style="color:#74849A">
        Live infrastructure monitoring and automatic recovery are not enabled.
    </span>
</div>
""", unsafe_allow_html=True)
