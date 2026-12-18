import os
import streamlit as st
from dotenv import load_dotenv
from hindsight_client import Hindsight
load_dotenv()
def remove_exact_duplicates(memories):
    unique_memories = []
    seen = set()

    for memory in memories:
        content = memory.text.strip()

        if content and content not in seen:
            seen.add(content)
            unique_memories.append(memory)

    return unique_memories


def organize_memories(memories):
    groups = {
        "Root Cause": [],
        "Impact": [],
        "Resolution": [],
        "Prevention / Follow-up": [],
        "Implementation Claims (Verify)": [],
        "Other Information": []
    }

    for memory in memories:
        text = memory.text.lower()

        # 1. Implementation claims
        if any(term in text for term in [
            "implemented",
            "deployed",
            "configured",
            "enabled",
            "introduced"
        ]):
            groups["Implementation Claims (Verify)"].append(memory)

        # 2. Resolution
        elif any(term in text for term in [
            "restored",
            "restarted",
            "resolved",
            "recovered",
            "fixed"
        ]):
            groups["Resolution"].append(memory)

        # 3. Root cause
        elif any(term in text for term in [
            "root cause",
            "caused by",
            "triggered by",
            "changed db_pool_size",
            "connection pool exhaustion"
        ]):
            groups["Root Cause"].append(memory)

        # 4. Impact
        elif any(term in text for term in [
            "http 503",
            "service unavailable",
            "service outage",
            "unavailability"
        ]):
            groups["Impact"].append(memory)

        # 5. Prevention
        elif any(term in text for term in [
            "prevention",
            "prevent recurrence",
            "validation",
            "prevent future"
        ]):
            groups["Prevention / Follow-up"].append(memory)

        else:
            groups["Other Information"].append(memory)

    return groups




st.set_page_config(page_title="OutageEcho", page_icon="🛰️", layout="wide")
st.title("🛰️ OutageEcho")
st.caption("Every incident leaves an echo. Make the next response smarter.")
def get_setting(name, default=""):
    try:
        return st.secrets.get(name, os.getenv(name, default))
    except Exception:
        return os.getenv(name, default)

api_key = get_setting("HINDSIGHT_API_KEY")
base_url = get_setting("HINDSIGHT_BASE_URL", "https://api.hindsight.ai")
bank_id = get_setting("HINDSIGHT_BANK_ID", "outageecho-incidents")

print("API KEY LOADED:", bool(api_key))
print("BASE URL:", base_url)
print("BANK ID:", bank_id)
@st.cache_resource
def get_hindsight_client(url, key):
    return Hindsight(base_url=url, api_key=key)


hindsight = None
connection_ok = False
connection_error = ""

if api_key:
    try:
        hindsight = get_hindsight_client(base_url, api_key)
        hindsight.get_version()
        connection_ok = True
    except Exception as e:
        connection_error = str(e)
print("HINDSIGHT CONNECTION ERROR:", connection_error)

with st.sidebar:
    st.header("Connection")
    st.write("Hindsight API:", "Configured" if api_key else "Not configured")
    st.write("Endpoint:", base_url)
    st.write("Memory bank:", bank_id)
    st.info("This is a starter demo. It does not execute commands or connect to live infrastructure.")
    if connection_ok:
        st.success("Hindsight connection verified!")
    elif connection_error:
        st.error(f"Hindsight connection failed: {connection_error}")
    else:
        st.warning("HINDSIGHT_API_KEY is missing.")
st.subheader("Incident response demo")
st.write("Use the synthetic incidents below to demonstrate how an agent can learn from a previous outage.")

col1, col2 = st.columns(2)
with col1:
    st.markdown("### 1. First incident")
    st.code("Checkout API returned HTTP 503. Database connection pool was exhausted.")
    st.markdown("**Verified postmortem**")
    st.write("A deployment changed DB_POOL_SIZE from 20 to 5. Restore it to 20 and restart the service. Prevent recurrence by validating pool configuration during deployment.")

if st.button("Prepare first incident memory", use_container_width=True):
    if not connection_ok:
        st.error("Hindsight is not connected. Check your API settings.")
    else:
        try:
            postmortem = (
                "Incident: Checkout API returned HTTP 503 because "
                "the database connection pool was exhausted. "
                "Root cause: A deployment changed DB_POOL_SIZE from "
                "20 to 5. Resolution: Restore DB_POOL_SIZE to 20 "
                "and restart the service. Prevention: Validate "
                "database pool configuration during deployment."
            )

            hindsight.retain(
                bank_id=bank_id,
                content=postmortem
            )

            st.session_state["first_memory"] = True
            st.success("Successfully stored the incident in Hindsight!")

        except Exception as e:
            st.error(f"Memory storage failed: {e}")
 
with col2:
    st.markdown("### 2. Similar incident")
    st.code("Checkout API is returning HTTP 503 again. Database connections are timing out.")

    if st.button("Check learned response", use_container_width=True):
        if not connection_ok:
            st.error("Hindsight is not connected. Check your API settings.")

        elif not st.session_state.get("first_memory"):
            st.warning("Store the first incident before testing recall.")

        else:
            try:
                result = hindsight.recall(
                    bank_id=bank_id,
                    query=(
                        "A checkout API returned HTTP 503 because "
                        "the database connection pool was exhausted. "
                        "What caused the previous incident and how "
                        "was it resolved?"
                    )
                )

                if result.results:
                    st.success("Retrieved memories from Hindsight!")

                    unique_memories = remove_exact_duplicates(result.results)
                    grouped_memories = organize_memories(unique_memories)
                    st.info(
                        f"Retrieved {len(result.results)} memories. "
                        f"Showing {len(unique_memories)} unique records."
                    )

                    for group_name, group_memories in grouped_memories.items():
                        if group_memories:
                            st.markdown(f"#### {group_name}")

                            for memory in group_memories:
                                st.write(memory.text)

                else:
                    st.warning(
                        "No relevant memories found. "
                        "Try again after a short wait."
                    )       

            except Exception as e:
                st.error(f"Memory retrieval failed: {e}")

    
    if st.button("Generate incident insights", use_container_width=True):

        if not connection_ok:
            st.error("Hindsight is not connected.")

        elif not st.session_state.get("first_memory"):
            st.warning("Store the first incident before reflection.")

        else:
            try:
                reflection = hindsight.reflect(
                    bank_id=bank_id,
                    query=(
                        "Analyze the stored checkout API HTTP 503 incident "
                        "experiences using only the available memories. "

                        "Identify the root cause, impact, resolution, "
                        "and prevention recommendations. "

                        "Distinguish verified facts from proposed actions "
                        "and unverified implementation claims. "

                        "A prevention recommendation does NOT prove "
                        "that it has been implemented. "

                        "A memory saying implemented is a claim, not proof. "
                        "Repeated memories do not count as independent evidence. "

                        "Require technical evidence such as a commit ID, "
                        "pull request, deployment record, or audit log "
                        "before marking implementation VERIFIED. "

                        "If technical evidence is missing, mark implementation "
                        "status UNVERIFIED. Never invent supporting evidence. "

                        "Distinguish repeated records of the same incident "
                        "from genuinely separate incidents. "

                        "Explain any uncertainty in the available records."
                    ),
                    budget="mid"
                )

                if reflection.text:
                    st.success("Incident reflection generated!")
                    st.markdown(reflection.text)
                else:
                    st.warning("No reflection was generated.")

            except Exception as e:
                st.error(f"Reflection failed: {e}")

st.subheader("Memory workflow")
st.markdown("- **retain()** — save the verified postmortem.\n- **recall()** — retrieve relevant memories for a new incident.\n- **reflect()** — identify a reusable lesson across incidents.")
st.warning("Important: the buttons currently demonstrate the workflow locally. Live Hindsight API integration must be configured and tested before claiming that memories are being stored or recalled from Hindsight.")
