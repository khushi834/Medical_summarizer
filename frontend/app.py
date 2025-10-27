# frontend/app.py
import streamlit as st
import requests
import re
import os
import json as _json

API_URL = os.getenv("API_URL", "http://127.0.0.1:8000")

st.set_page_config(page_title="Medical Summarizer", layout="wide")
st.title("🩺 Medical Summarizer")

SYMPTOM_KEYWORDS = [
    "fever", "cough", "headache", "fatigue", "pain", "nausea",
    "vomiting", "rash", "dizziness"
]
DIAGNOSIS_KEYWORDS = [
    "diabetes", "hypertension", "asthma", "pneumonia",
    "tuberculosis", "covid-19", "cancer"
]
MEDICATION_KEYWORDS = [
    "paracetamol", "ibuprofen", "metformin", "aspirin", "amoxicillin",
    "atorvastatin", "omeprazole", "insulin", "prednisone"
]

# Restore login from query params (persisted in URL)
params = st.query_params
if "token" in params and "username" in params:
    if isinstance(params["token"], list):
        st.session_state["token"] = params["token"][0]
    else:
        st.session_state["token"] = params["token"]
    if isinstance(params["username"], list):
        st.session_state["username"] = params["username"][0]
    else:
        st.session_state["username"] = params["username"]

# ensure session_state keys exist
if "token" not in st.session_state:
    st.session_state["token"] = None
if "username" not in st.session_state:
    st.session_state["username"] = None

# Sidebar
st.sidebar.image("https://cdn-icons-png.flaticon.com/512/2966/2966488.png", width=100)
if st.session_state["username"]:
    st.sidebar.success(f"👋 Hello, {st.session_state['username']}")
    if st.sidebar.button("🚪 Logout"):
        st.session_state["token"] = None
        st.session_state["username"] = None
        # clear url query params to forget token
        st.query_params.clear()
        st.experimental_rerun()
else:
    st.sidebar.info("Not logged in")

# default page
default_page = "About" if st.session_state.get("token") else "Login"

menu = st.sidebar.radio(
    "📂 Menu",
    ["Signup", "Login", "New Record", "My Records", "About"],
    index=["Signup", "Login", "New Record", "My Records", "About"].index(default_page)
)

def extract_symptoms(text):
    return list({kw for kw in SYMPTOM_KEYWORDS if re.search(rf"\b{kw}\b", text, re.IGNORECASE)})

def extract_diagnoses(text):
    return list({kw for kw in DIAGNOSIS_KEYWORDS if re.search(rf"\b{kw}\b", text, re.IGNORECASE)})

def extract_medications(text):
    return list({kw for kw in MEDICATION_KEYWORDS if re.search(rf"\b{kw}\b", text, re.IGNORECASE)})

def login_api(username, password):
    try:
        return requests.post(f"{API_URL}/login", json={"username": username, "password": password}, timeout=10)
    except Exception as e:
        st.error(f"Login error: {e}")
        return None

def signup_api(username, password):
    try:
        return requests.post(f"{API_URL}/signup", json={"username": username, "password": password}, timeout=10)
    except Exception as e:
        st.error(f"Signup error: {e}")
        return None

def create_record_api(title, text):
    headers = {"Authorization": f"Bearer {st.session_state['token']}"} if st.session_state.get("token") else {}
    try:
        return requests.post(f"{API_URL}/records", json={"title": title, "original_text": text}, headers=headers, timeout=30)
    except Exception as e:
        st.error(f"Create record error: {e}")
        return None

def list_records_api():
    headers = {"Authorization": f"Bearer {st.session_state['token']}"} if st.session_state.get("token") else {}
    try:
        return requests.get(f"{API_URL}/records", headers=headers, timeout=15)
    except Exception as e:
        st.error(f"Fetch records error: {e}")
        return None

def update_record_title_api(record_id, new_title):
    headers = {"Authorization": f"Bearer {st.session_state['token']}", "Content-Type": "application/json"}
    try:
        return requests.patch(f"{API_URL}/records/{record_id}", json={"title": new_title}, headers=headers, timeout=10)
    except Exception as e:
        st.error(f"Update title error: {e}")
        return None

# PAGES
if menu == "Signup":
    st.subheader("🆕 Create Account")
    with st.form("signup_form"):
        username = st.text_input("Username")
        password = st.text_input("Password", type="password")
        if st.form_submit_button("Signup"):
            if username and password:
                r = signup_api(username, password)
                if r and r.status_code == 200:
                    st.success("✅ Signup successful — please login.")
                else:
                    try:
                        st.error(r.json().get("detail", "Signup failed") if r else "Connection error")
                    except Exception:
                        st.error("Signup failed")
            else:
                st.warning("Please enter username and password.")

elif menu == "Login":
    st.subheader("🔐 Login")
    with st.form("login_form"):
        username = st.text_input("Username")
        password = st.text_input("Password", type="password")
        if st.form_submit_button("Login"):
            r = login_api(username, password)
            if r and r.status_code == 200:
                token = r.json().get("access_token")
                st.session_state["token"] = token
                st.session_state["username"] = username
                # persist token+username in URL so refresh won't log out
                st.query_params["token"] = token
                st.query_params["username"] = username
                st.success("✅ Logged in successfully")
                st.experimental_rerun()
            else:
                try:
                    st.error(r.json().get("detail", "Login failed") if r else "Connection error")
                except Exception:
                    st.error("Login failed")

elif menu == "New Record":
    if not st.session_state["token"]:
        st.info("🔑 Please log in first.")
    else:
        st.subheader("📝 New Medical Record")
        with st.form("record_form"):
            title = st.text_input("Record Title")
            notes = st.text_area("Medical notes", height=300)
            st.caption(f"{len(notes)} characters")
            if notes.strip():
                preview = {
                    "symptoms": extract_symptoms(notes),
                    "medications": extract_medications(notes),
                    "diagnoses": extract_diagnoses(notes)
                }
                st.markdown("**🔍 Detected Key Terms (offline preview):**")
                st.json(preview)
            if st.form_submit_button("Summarize & Save"):
                if not title.strip() or not notes.strip():
                    st.warning("Please provide title and notes.")
                else:
                    res = create_record_api(title.strip(), notes.strip())
                    if res and res.status_code == 200:
                        data = res.json()
                        st.success("✅ Record saved")
                        with st.expander("Summary", expanded=True):
                            st.write(data.get("summary", "No summary"))
                        with st.expander("Key terms", expanded=False):
                            kt = data.get("key_terms")
                            try:
                                if isinstance(kt, str):
                                    kt = _json.loads(kt)
                                st.json(kt)
                            except Exception:
                                st.write(kt)
                    else:
                        try:
                            st.error(res.json().get("detail", "Error saving record") if res else "Unknown error")
                        except Exception:
                            st.error("Error saving record")

elif menu == "My Records":
    if not st.session_state["token"]:
        st.info("🔑 Please log in first.")
    else:
        st.subheader("📂 Your Medical Records")
        r = list_records_api()
        if r and r.status_code == 200:
            records = r.json()
            if not records:
                st.info("No records found.")
            else:
                col1, col2 = st.columns([3, 1])
                with col1:
                    search_term = st.text_input("🔍 Search records", "")
                with col2:
                    sort_opt = st.selectbox("Sort by", ["Newest first", "Oldest first", "Title (A-Z)"])
                st.write("")
                term = (search_term or "").lower().strip()
                def matches(rec):
                    t = (rec.get("title") or "").lower()
                    s = (rec.get("summary") or "").lower()
                    return term in t or term in s

                filtered = records
                if term:
                    filtered = [rec for rec in records if matches(rec)]

                if sort_opt == "Newest first":
                    filtered.sort(key=lambda x: x.get("created_at") or "", reverse=True)
                elif sort_opt == "Oldest first":
                    filtered.sort(key=lambda x: x.get("created_at") or "")
                else:
                    filtered.sort(key=lambda x: (x.get("title") or "").lower())

                for rec in filtered:
                    rec_id = rec.get("id")
                    created = rec.get("created_at") or ""
                    with st.expander(f"{rec.get('title', 'Untitled')} — {created}"):
                        with st.form(f"edit_{rec_id}"):
                            new_title = st.text_input("Edit title", value=rec.get("title",""), key=f"title_{rec_id}")
                            if st.form_submit_button("Save title"):
                                if new_title.strip():
                                    upd = update_record_title_api(rec_id, new_title.strip())
                                    if upd and upd.status_code == 200:
                                        st.success("Title updated")
                                        st.experimental_rerun()
                                    else:
                                        try:
                                            st.error(upd.json().get("detail", "Failed to update") if upd else "Failed to update")
                                        except Exception:
                                            st.error("Failed to update")
                                else:
                                    st.error("Title cannot be empty")
                        st.markdown("**Summary:**")
                        st.write(rec.get("summary","No summary"))
                        st.markdown("**Key terms:**")
                        kt = rec.get("key_terms")
                        try:
                            if isinstance(kt, str):
                                kt = _json.loads(kt)
                            st.json(kt)
                        except Exception:
                            st.write(kt)
                st.caption(f"Showing {len(filtered)} of {len(records)} records")
        else:
            try:
                st.error(r.json() if r else "No response from server")
            except Exception:
                st.error("Failed to fetch records")

elif menu == "About":
    st.subheader("ℹ️ About")
    if st.session_state.get("token"):
        st.success(f"👋 Welcome back, {st.session_state.get('username')}")
        st.write("""
You are logged in and can now:  
- 📝 Create new medical summaries from your notes.  
- 📂 View your past records anytime.  
- 📤 Download or share your summaries securely.  

💡 **Pro Tip:** Use the "New Record" page to quickly generate summaries, and check "My Records" for your history.
        """)
    else:
        st.info("Demo medical summarizer. Signup/Login to use features.")
