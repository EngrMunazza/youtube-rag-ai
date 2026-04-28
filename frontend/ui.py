import streamlit as st
import requests
import re

st.set_page_config(page_title="YouTube RAG AI", page_icon="🎥", layout="wide")

# BASE_URL points to the Docker service name
BASE_URL = "http://rag-app:8000"

def make_timestamps_clickable(text, video_url):
    """Finds [MM:SS] and turns them into clickable YouTube links."""
    # Regex to find [01:22] style timestamps
    timestamp_regex = r"\[(\d{2}):(\d{2})\]"
    
    def replace_with_link(match):
        mins = int(match.group(1))
        secs = int(match.group(2))
        total_seconds = (mins * 60) + secs
        # Create YouTube link with t=seconds parameter
        url_with_time = f"{video_url}&t={total_seconds}s"
        return f"[**[{match.group(1)}:{match.group(2)}]**]({url_with_time})"

    return re.sub(timestamp_regex, replace_with_link, text)

st.title("🎥 YouTube Video Intelligence")
st.markdown("Interact with any YouTube video using AI with clickable timestamps.")
st.markdown("---")

# 1. Sidebar Authentication
with st.sidebar:
    st.header("🔐 User Access")
    if "token" not in st.session_state:
        auth_mode = st.radio("Choose Mode", ["Login", "Signup"])
        email = st.text_input("Email")
        password = st.text_input("Password", type="password")
        
        if st.button(auth_mode):
            path = "/auth/login" if auth_mode == "Login" else "/auth/signup"
            try:
                res = requests.post(f"{BASE_URL}{path}", json={"email": email, "password": password})
                if res.status_code == 200:
                    st.session_state.token = res.json().get("access_token")
                    st.success("Welcome!")
                    st.rerun()
                else:
                    st.error(f"Failed: {res.json().get('detail', 'Auth Error')}")
            except Exception as e:
                st.error(f"Connection Error: {e}")
    else:
        st.success("Logged In")
        if st.button("Logout"):
            for key in list(st.session_state.keys()):
                del st.session_state[key]
            st.rerun()

# 2. Main Interface
if "token" in st.session_state:
    headers = {"Authorization": f"Bearer {st.session_state.token}"}
    
    # --- Ingest Section ---
    st.header("📥 Index New Video")
    col1, col2 = st.columns([3, 1])
    with col1:
        video_url_input = st.text_input("YouTube URL", placeholder="https://youtube.com...")
        if video_url_input:
            st.session_state.active_url = video_url_input.strip()

    with col2:
        st.write("##") 
        if st.button("Analyze Video", use_container_width=True):
            if "active_url" in st.session_state:
                with st.spinner("Transcribing and indexing..."):
                    payload = {"video_url": st.session_state.active_url}
                    res = requests.post(f"{BASE_URL}/api/ingest", json=payload, headers=headers)
                    
                    if res.status_code == 200:
                        st.session_state.current_video_id = res.json().get("video_id")
                        count = res.json().get("chunks_processed")
                        st.success(f"Video Indexed! Processed {count} segments.")
                    else:
                        st.error(f"Ingest failed: {res.text}")
            else:
                st.warning("Please paste a URL first.")

    st.markdown("---")

    # --- Chat Section ---
    if "current_video_id" in st.session_state:
        st.info(f"Currently chatting about Video ID: **{st.session_state.current_video_id}**")
        st.header("💬 Ask about the Video")
        
        user_query = st.text_input("What would you like to know?")
        
        if st.button("Ask AI"):
            if user_query:
                with st.spinner("Searching video context..."):
                    chat_data = {
                        "query": user_query.strip(), 
                        "video_url": st.session_state.active_url 
                    }
                    res = requests.post(f"{BASE_URL}/api/chat", json=chat_data, headers=headers)
                    
                    if res.status_code == 200:
                        ans = res.json().get("answer")
                        ctx = res.json().get("context_used")
                        
                        # Apply clickable timestamps to the context view
                        clickable_ctx = make_timestamps_clickable(ctx, st.session_state.active_url)
                        
                        st.chat_message("assistant").markdown(ans)
                        with st.expander("📚 View Source Context (Click time to watch)"):
                            st.markdown(clickable_ctx)
                    else:
                        st.error(f"Chat failed ({res.status_code}): {res.text}")
            else:
                st.warning("Please enter a question.")
else:
    st.info("Please Login or Signup from the sidebar to start.")
