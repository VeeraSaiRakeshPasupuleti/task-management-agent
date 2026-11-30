
import streamlit as st
import requests

# -----------------------------
# Configuration
# -----------------------------

API_URL = "http://127.0.0.1:8000/chat"

st.set_page_config(
    page_title="Personal Task Manager AI",
    page_icon="🤖",
    layout="centered"
)

# -----------------------------
# Page Header
# -----------------------------

st.title("🤖 Personal Task Manager AI")

st.caption(
    "Your AI-powered assistant to manage daily tasks."
)

st.divider()

# -----------------------------
# Initialize Chat History
# -----------------------------

if "messages" not in st.session_state:
    st.session_state.messages = []

# -----------------------------
# Display Previous Messages
# -----------------------------

for message in st.session_state.messages:

    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# -----------------------------
# Chat Input
# -----------------------------

user_input = st.chat_input(
    "Ask me to manage your tasks..."
)

if user_input:

    # Display user message
    st.session_state.messages.append({
        "role": "user",
        "content": user_input
    })

    with st.chat_message("user"):
        st.markdown(user_input)

    # Call FastAPI
    with st.chat_message("assistant"):

        with st.spinner("Thinking..."):

            try:

                response = requests.post(
                    API_URL,
                    json={
                        "conversation_id":"user-101",
                        "message": user_input
                    },
                    timeout=60
                )

                response.raise_for_status()

                result = response.json()

                ai_response = result["response"]

            except requests.exceptions.Timeout:
                ai_response = (
                    "The request timed out. Please try again."
                )

            except requests.exceptions.ConnectionError:
                ai_response = (
                    "Unable to connect to the backend. "
                    "Please make sure FastAPI is running."
                )

            except requests.exceptions.HTTPError:
                ai_response = (
                    "The backend returned an error. "
                    "Please check the FastAPI logs."
                )

            except (ValueError, KeyError):
                ai_response = (
                    "Received an invalid response from the backend."
                )

            except requests.exceptions.RequestException:
                ai_response = (
                    "An error occurred while communicating "
                    "with the backend."
                )

        st.markdown(ai_response)

    # Save assistant response
    st.session_state.messages.append({
        "role": "assistant",
        "content": ai_response
    })
