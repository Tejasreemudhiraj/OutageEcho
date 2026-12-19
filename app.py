
import asyncio
from concurrent.futures import ThreadPoolExecutor
import os
import streamlit as st
from dotenv import load_dotenv
from hindsight_client import Hindsight

# Load environment variables
load_dotenv()

st.set_page_config(
    page_title="OutageEcho",
    page_icon="🛰️",
    layout="wide"
)


# ---------------- CONFIGURATION ----------------

def get_setting(name, default=""):
    try:
        return st.secrets.get(name, os.getenv(name, default))
    except Exception:
        return os.getenv(name, default)


api_key = get_setting("HINDSIGHT_API_KEY")
base_url = get_setting(
    "HINDSIGHT_BASE_URL",
    "https://api.hindsight.ai"
)
bank_id = get_setting(
    "HINDSIGHT_BANK_ID",
    "outageecho-incidents"
)


def get_hindsight_client(url, key):
    return Hindsight(base_url=url, api_key=key)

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

# ---------------- CONNECTION ----------------


# ---------------- CONNECTION ----------------

st.sidebar.title("Connection")

if not api_key:
    st.sidebar.error("Hindsight API key not configured.")
    st.error("Please configure HINDSIGHT_API_KEY in Streamlit secrets.")
    st.stop()

try:
    run_hindsight("get_version")

    st.sidebar.success("Hindsight connection verified!")
    st.sidebar.write(f"Memory bank: {bank_id}")

except Exception as e:
    st.sidebar.error("Hindsight connection failed.")
    st.error(f"Connection error: {e}")
    st.stop()



# ---------------- SESSION STATE ----------------

if "incident_record" not in st.session_state:
    st.session_state.incident_record = ""

if "recall_results" not in st.session_state:
    st.session_state.recall_results = None

if "analysis_result" not in st.session_state:
    st.session_state.analysis_result = None


# ---------------- MAIN APPLICATION ----------------

st.title("🛰️ OutageEcho")

st.caption(
    "Every incident leaves an echo. "
    "Make the next response smarter."
)

st.markdown(
    "Record incidents, retrieve previous experiences, "
    "and generate investigation insights using Hindsight."
)


# ---------------- INCIDENT INTAKE ----------------

st.header("1. Record a new incident")

with st.form("incident_form"):

    title = st.text_input(
        "Incident title",
        placeholder="Example: Checkout API Failure"
    )

    service = st.text_input(
        "Affected service",
        placeholder="Example: Checkout API"
    )

    severity = st.selectbox(
        "Severity",
        ["Low", "Medium", "High", "Critical"]
    )

    description = st.text_area(
        "Incident description",
        placeholder="Describe what happened..."
    )

    root_cause = st.text_area(
        "Known root cause",
        placeholder="What caused the incident? Enter unknown if not known."
    )

    resolution = st.text_area(
        "Resolution",
        placeholder="How was the incident resolved?"
    )

    prevention = st.text_area(
        "Prevention / Follow-up",
        placeholder="What can prevent this from happening again?"
    )

    submitted = st.form_submit_button(
        "Save Incident",
        use_container_width=True
    )


if submitted:

    if not title.strip() or not description.strip():
        st.warning("Please enter an incident title and description.")

    else:
        incident_record = f"""
Incident Title: {title}
Affected Service: {service}
Severity: {severity}

Description:
{description}

Known Root Cause:
{root_cause or "Unknown"}

Resolution:
{resolution or "Not yet resolved"}

Prevention and Follow-up:
{prevention or "Not yet specified"}
"""

        try:
            run_hindsight(
                "retain",
                bank_id=bank_id,
                content=incident_record
            )

            st.session_state.incident_record = incident_record
            st.session_state.recall_results = None
            st.session_state.analysis_result = None

            st.success("Incident successfully stored in Hindsight!")

        except Exception as e:
            st.error(f"Could not store incident: {e}")


# ---------------- INVESTIGATION ----------------

st.divider()
st.header("2. Investigate an incident")

current_incident = st.text_area(
    "Incident details for investigation",
    value=st.session_state.incident_record,
    height=180,
    placeholder="Enter the incident details you want to investigate..."
)

col1, col2 = st.columns(2)


# ---------------- RECALL ----------------

with col1:

    if st.button(
        "Find Similar Incidents",
        use_container_width=True
    ):

        if not current_incident.strip():
            st.warning("Enter incident details first.")

        else:
            with st.spinner("Searching Hindsight memories..."):

                try:
                    result = run_hindsight(
                        "recall",
                        bank_id=bank_id,
                        query=current_incident
                    )

                    st.session_state.recall_results = result
                    st.success("Memory search completed!")

                except Exception as e:
                    st.error(f"Memory search failed: {e}")


# ---------------- REFLECT ----------------

with col2:

    if st.button(
        "Generate Incident Analysis",
        use_container_width=True
    ):

        if not current_incident.strip():
            st.warning("Enter incident details first.")

        else:
            with st.spinner("Generating incident analysis..."):

                try:
                    result = run_hindsight(
                        "reflect",
                        bank_id=bank_id,
                        query=f"""
Analyze this incident using relevant historical memories.

Current incident:
{current_incident}

Provide:
1. Possible root cause.
2. Impact.
3. Relevant similar past incidents.
4. Previously successful resolutions.
5. Recommended investigation steps.
6. Recommended recovery steps.
7. Prevention measures.
8. Uncertainties and information that needs verification.

Clearly distinguish historical information from current observations.
Do not invent evidence or assume that two incidents have the same root cause.
Do not claim that a recovery action has been executed or verified.
""",
                        budget="mid"
                    )

                    st.session_state.analysis_result = result
                    st.success("Incident analysis generated!")

                except Exception as e:
                    st.error(f"Analysis failed: {e}")


# ---------------- DISPLAY RECALL ----------------

if st.session_state.recall_results is not None:

    st.subheader("Similar Incident Memories")

    result = st.session_state.recall_results
    memories = getattr(result, "results", None)

    if memories is None:
        st.write(result)

    elif not memories:
        st.info("No matching memories were returned.")

    else:
        seen = set()

        for memory in memories:
            content = getattr(memory, "text", str(memory)).strip()

            if content and content not in seen:
                seen.add(content)
                st.markdown("---")
                st.write(content)


# ---------------- DISPLAY ANALYSIS ----------------

if st.session_state.analysis_result is not None:

    st.subheader("Incident Analysis")

    analysis = st.session_state.analysis_result

    st.write(
        getattr(analysis, "text", analysis)
    )


# ---------------- INCIDENT HISTORY ----------------

st.divider()
st.header("3. Search Incident History")

history_query = st.text_input(
    "Search previous incidents",
    placeholder="Example: database connection failures"
)

if st.button("Search Incident History"):

    if not history_query.strip():
        st.warning("Enter a search term.")

    else:
        with st.spinner("Searching incident history..."):

            try:
                history = run_hindsight(
                    "recall",
                    bank_id=bank_id,
                    query=history_query
                )

                memories = getattr(history, "results", [])

                if memories:
                    for memory in memories:
                        st.markdown("---")
                        st.write(
                            getattr(memory, "text", str(memory))
                        )

                else:
                    st.info("No matching incidents found.")

            except Exception as e:
                st.error(f"History search failed: {e}")


# ---------------- FOOTER ----------------

st.divider()

st.caption(
    "OutageEcho | Incident memory and investigation assistant. "
    "Live infrastructure monitoring and automatic recovery "
    "are not currently enabled."
)
