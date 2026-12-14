from re import S
from turtle import position

from idna import valid_contextj
import streamlit as st
from config import get_chat  # Assuming your function in config.py is named get_chat

st.set_page_config(page_title="Streamlit Chat", page_icon="💬")
st.title("Chatbot")

if "setup_complete" not in st.session_state:
    st.session_state.setup_complete = False
if "user_message_count" not in st.session_state:
    st.session_state.user_message_count=0
if "feedback_shown" not in st.session_state:
    st.session_state.feedback_shown = False
if "messages" not in st.session_state:
    st.session_state.messages = []
if "chat_complete" not in st.session_state:
    st.session_state.chat_complete = False
def complete_setup():
    st.session_state.setup_complete = True
    
if not st.session_state.setup_complete:
    st.subheader("personal information", divider='rainbow')
    session = st.session_state
    if "name" not in session:
        session['name']=''
    if "experience" not in session:
        session['experience']=''
    if "skills" not in session:
        session['skills']=''
        
    session['name'] = st.text_input(label='Name',max_chars=None,value=session['name'],placeholder="Enter your name")
    session['experience'] = st.text_area(label="Experience",height=None,max_chars=None,value=session['experience'],placeholder="Describe your experience")
    session['skills'] = st.text_area(label='Skills',height=None,max_chars=None,value=session['skills'],placeholder="List your skills")

    st.write(f"**Your Name**:{session['name']}")
    st.write(f"**Your Experience**:{session['experience']}")
    st.write(f"**Your Skills**:{session['skills']}")

    st.subheader('Compnay and position', divider='rainbow')
    col1,col2 = st.columns(2)
    with col1:
        session['level'] = st.radio(
            "choose level",
            key="visibility",
            options=['Junior',"Mid-level",'Senior']
        )

    with col2:
        session['position'] = st.selectbox(
            "Choose a position",
            ("Data Scientist","Data Engineer","ML Engineer","BI Analyst","Financial Analyst")
        )

    session['company'] = st.selectbox(
        "Choose a company",
        ("Amazon","Meta","Apple","TCS","Deutsche bank")
    )

    st.write(f"**Your information**:{session['level']} - {session['position']} - {session['company']}")
    
    if st.button("start Interview",on_click=complete_setup):
        st.write("Setup complete. Starting interview...")

if st.session_state.setup_complete and not st.session_state.feedback_shown and not st.session_state.chat_complete:
    session = st.session_state
    st.info("""
            Start by introducing yourself
            """,
            icon="")
    if "openai_model" not in st.session_state:
        st.session_state["openai_model"] = "gemini-3.5-flash-lite"

    # Initialize the LLM using the model stored in session_state
    llm = get_chat(model=st.session_state["openai_model"])

    if not st.session_state.messages:
        st.session_state.messages = [{
            "role":"system",
            "content":f"You are an HR executive that interviews an interviewee called {session['name']} "
                      f" with experience {session['experience']} and skills {session['skills']}. "
                      f" You should interview them for the position {session['level']} {session['position']} at the company {
                      session['company']}"}]

    for message in st.session_state.messages:
        if message['role']!='system':
            with st.chat_message(message['role']):
                st.markdown(message['content'])
                
    # Display previous messages on app rerun
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    # Handle new user input
    if st.session_state.user_message_count<5:
        if prompt := st.chat_input("Your answer.",max_chars=1000):
            st.session_state.messages.append({"role": "user", "content": prompt})
            with st.chat_message("user"):
                st.markdown(prompt)
            if st.session_state.user_message_count<4:
                with st.chat_message("assistant"):
                    stream = llm.stream(st.session_state.messages)
                    response = st.write_stream(stream)
                st.session_state.messages.append({"role": "assistant", "content": response})
            st.session_state.user_message_count +=1
            
    if st.session_state.user_message_count>=5:
        st.session_state.chat_complete = True