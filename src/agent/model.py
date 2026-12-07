from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
import os
load_dotenv()

model = init_chat_model(
    model=os.getenv("MODEL"),
    model_provider="groq",
    api_key=os.getenv("GROQ_API_KEY"),
)
