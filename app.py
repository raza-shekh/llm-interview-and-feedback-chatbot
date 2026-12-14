import streamlit as st
from config import get_chat

DEFAULT_MODEL = "gemini-3.5-flash-lite"
MAX_USER_MESSAGES = 5


def init_session_state():
    """Initialize all required session state variables."""
    defaults = {
        "setup_complete": False,
        "user_message_count": 0,
        "chat_complete": False,
        "messages": [],
        "openai_model": DEFAULT_MODEL,
        "name": "",
        "experience": "",
        "skills": "",
        "level": "Junior",
        "position": "Data Scientist",
        "company": "Amazon",
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def complete_setup():
    """Callback to mark setup as complete if required fields are filled."""
    if st.session_state.name.strip():
        st.session_state.setup_complete = True
    else:
        st.warning("Please enter your name before starting the interview.")


def restart_interview():
    """Callback to clear session state and return to a fresh setup form."""
    st.session_state.clear()


def build_interviewer_prompt() -> str:
    """Create the system prompt for the AI interviewer."""
    s = st.session_state
    return (
        f"You are an HR executive interviewing a candidate named {s.name} "
        f"with experience in '{s.experience}' and skills in '{s.skills}'. "
        f"Conduct a realistic job interview for the {s.level} {s.position} "
        f"role at {s.company}. Ask one question at a time."
    )


def render_setup_form():
    """Render Phase 1: Candidate Information & Role Selection."""
    st.subheader("Personal Information", divider="rainbow")

    st.session_state.name = st.text_input(
        label="Name",
        value=st.session_state.name,
        placeholder="Enter your name",
    )
    st.session_state.experience = st.text_area(
        label="Experience",
        value=st.session_state.experience,
        placeholder="Describe your experience",
    )
    st.session_state.skills = st.text_area(
        label="Skills",
        value=st.session_state.skills,
        placeholder="List your skills",
    )

    st.subheader("Company and Position", divider="rainbow")
    col1, col2 = st.columns(2)
    with col1:
        st.session_state.level = st.radio(
            "Choose level",
            options=["Junior", "Mid-level", "Senior"],
            index=["Junior", "Mid-level", "Senior"].index(st.session_state.level),
        )
    with col2:
        positions = (
            "Data Scientist",
            "Data Engineer",
            "ML Engineer",
            "BI Analyst",
            "Financial Analyst",
        )
        st.session_state.position = st.selectbox("Choose a position", positions)

    companies = ("Amazon", "Meta", "Apple", "TCS", "Deutsche bank")
    st.session_state.company = st.selectbox("Choose a company", companies)

    st.markdown("---")
    st.write(
        f"**Summary:** {st.session_state.name or 'Candidate'} | "
        f"{st.session_state.level} {st.session_state.position} at {st.session_state.company}"
    )

    st.button("Start Interview", type="primary", on_click=complete_setup)


def render_interview_chat():
    """Render Phase 2: Interactive Q&A Chat."""
    st.info("Start by introducing yourself.", icon="ℹ️")

    llm = get_chat(model=st.session_state.openai_model)

    # Seed system prompt on first load
    if not st.session_state.messages:
        st.session_state.messages = [
            {"role": "system", "content": build_interviewer_prompt()}
        ]

    # Display chat history (excluding system prompt)
    for message in st.session_state.messages:
        if message["role"] != "system":
            with st.chat_message(message["role"]):
                st.markdown(message["content"])

    # Handle user input
    if st.session_state.user_message_count < MAX_USER_MESSAGES:
        if prompt := st.chat_input("Your answer...", max_chars=1000):
            st.session_state.messages.append({"role": "user", "content": prompt})
            with st.chat_message("user"):
                st.markdown(prompt)

            # Generate interviewer response for the first 4 turns
            if st.session_state.user_message_count < MAX_USER_MESSAGES - 1:
                with st.chat_message("assistant"):
                    stream = llm.stream(st.session_state.messages)
                    response = st.write_stream(stream)
                st.session_state.messages.append(
                    {"role": "assistant", "content": response}
                )

            st.session_state.user_message_count += 1

            if st.session_state.user_message_count >= MAX_USER_MESSAGES:
                st.session_state.chat_complete = True
                st.rerun()


def render_feedback():
    """Render Phase 3: Interview Evaluation & Restart Option."""
    st.subheader("Feedback", divider="rainbow")

    if "feedback_text" not in st.session_state:
        conversation_history = "\n".join(
            f"{msg['role']}: {msg['content']}"
            for msg in st.session_state.messages
            if msg["role"] != "system"
        )

        feedback_llm = get_chat(model=st.session_state.openai_model)
        feedback_messages = [
            {
                "role": "system",
                "content": (
                    "You are a helpful tool that provides feedback on an interviewee's performance.\n"
                    "Before the feedback, give a score from 1 to 10.\n"
                    "Follow this exact format:\n"
                    "Overall Score: <score>/10\n"
                    "Feedback: <detailed feedback>\n"
                    "Give only the feedback and do not ask any additional questions."
                ),
            },
            {
                "role": "user",
                "content": (
                    "Evaluate the following interview transcript. Remember you are only an evaluation tool "
                    f"and should not continue the conversation:\n\n{conversation_history}"
                ),
            },
        ]

        with st.spinner("Generating feedback..."):
            stream = feedback_llm.stream(feedback_messages)
            st.session_state.feedback_text = st.write_stream(stream)
    else:
        st.markdown(st.session_state.feedback_text)

    st.markdown("---")
    st.button("Restart Interview", type="primary", on_click=restart_interview)


def main():
    st.set_page_config(page_title="AI Interview Chatbot", page_icon="💬")
    st.title("AI Interview Chatbot")

    init_session_state()

    if not st.session_state.setup_complete:
        render_setup_form()
    elif not st.session_state.chat_complete:
        render_interview_chat()
    else:
        render_feedback()


if __name__ == "__main__":
    main()
