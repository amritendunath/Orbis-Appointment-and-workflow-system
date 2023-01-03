import streamlit as st
import requests

st.set_page_config(page_title="Orbis - Appointment Assistant", page_icon="🏥")
st.title("Orbis: Appointment & Workflow Assistant")

if "messages" not in st.session_state:
    st.session_state.messages = []

if "thread_id" not in st.session_state:
    st.session_state.thread_id = "111222"

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

if prompt := st.chat_input("Ask about appointments or doctor availability..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            try:
                response = requests.post(
                    "http://localhost:8000/api/v1/generate-stream/",
                    json={"query": prompt},
                    headers={"X-THREAD-ID": st.session_state.thread_id}
                )
                answer = response.json().get("answer", "Sorry, something went wrong.")
            except Exception as e:
                answer = f"Error connecting to backend: {str(e)}"
        st.markdown(answer)
    st.session_state.messages.append({"role": "assistant", "content": answer})
