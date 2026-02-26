import streamlit as st
import openai
from openai import OpenAI
from streamlit_chat import message
import os
from dotenv import load_dotenv
import json

# Load environment variables
load_dotenv()

# Set up the OpenAI API key
openai.api_key = os.getenv('OPENAI_API_KEY')

# Initialize the OpenAI client
client = OpenAI()

def api_calling(prompt, session_history):
    response = client.chat.completions.create(
        model="gpt-3.5-turbo",
        messages=session_history + [{"role": "user", "content": prompt}],
        max_tokens=1024,
        temperature=0.5
    )
    return response.choices[0].message.content

def load_document_context(file_path):
    try:
        with open(file_path, 'r', encoding='utf-8') as file:
            lines = [line for line in file if line.strip()]
            if len(lines) > 10:
                return [{"role": "system", "content": None, "error": "The file has more than 10 lines."}]
            return [{"role": "system", "content": ''.join(lines)}]
    except FileNotFoundError:
        return [{"role": "system", "content": None, "error": "File not found."}]

def read_uploaded_file(uploaded_file):
    string_data = uploaded_file.getvalue().decode("utf-8")
    lines = [line for line in string_data.split('\n') if line.strip()]
    if len(lines) > 10:
        return [{"role": "system", "content": None, "error": "The uploaded file has more than 10 lines."}]
    return [{"role": "system", "content": '\n'.join(lines)}]

def setup_streamlit_ui():
    st.title("ChatGPT ChatBot With Streamlit and OpenAI")
    input_option = st.radio("Choose your input source:", ("Manual Input", "Read from File", "Upload File"))

    if 'user_input' not in st.session_state:
        st.session_state['user_input'] = []

    if 'openai_response' not in st.session_state:
        st.session_state['openai_response'] = []

    document_content = None
    if input_option == "Read from File":
        document_content = load_document_context(r"C:\Users\Sorana\Desktop\NESS\Streamlit\script.txt")
        if document_content[0]['content'] is None:
            st.error(document_content[0]['error'])
        else:
            st.text(document_content[0]['content'])

    elif input_option == "Upload File":
        uploaded_file = st.file_uploader("Choose a file to upload", type=['txt'])
        if uploaded_file:
            document_content = read_uploaded_file(uploaded_file)
            if document_content[0]['content'] is None:
                st.error(document_content[0]['error'])
            else:
                st.text(document_content[0]['content'])

    if document_content:
        user_input = st.text_area("Ask a question based on the document:")
        submit_button = st.button("Submit")
        if submit_button:
            output = api_calling(user_input, document_content)
            output = output.lstrip("\n")
            st.session_state.user_input.append(user_input)
            st.session_state.openai_response.append(output)

    elif input_option == "Manual Input":
        user_input = st.text_area("Write here", key="input")
        submit_button = st.button("Submit")
        if submit_button:
            output = api_calling(user_input, [])
            output = output.lstrip("\n")
            st.session_state.user_input.append(user_input)
            st.session_state.openai_response.append(output)

    message_history = st.empty()

    if st.session_state['user_input']:
        for i in range(len(st.session_state['user_input']) - 1, -1, -1):
            message(st.session_state["user_input"][i], key=str(i), avatar_style="icons")
            message(st.session_state['openai_response'][i], avatar_style="miniavs", is_user=True, key=str(i) + 'data_by_user')

# Function called if script run as main module
# For testing
if _name_ == '_main_':
    setup_streamlit_ui()