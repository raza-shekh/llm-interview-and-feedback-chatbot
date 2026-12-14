import os
from dotenv import find_dotenv, load_dotenv
from langchain_openai import ChatOpenAI
load_dotenv()

def get_chat(model="gemini-3.5-flash-lite", temperature=0, max_tokens=100):
    """Returns a configured ChatOpenAI instance."""
    return ChatOpenAI(
        model=model,
        api_key=os.getenv("GEMINI_API_KEY"),
        base_url=os.getenv("GOOGLE_BASE_URL"),
        temperature=temperature,
        max_tokens=max_tokens,
    )

# Default instance ready to import directly   
chat = get_chat()
