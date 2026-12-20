import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

client = OpenAI(
    api_key=os.getenv("OPENAI_API_KEY")
)

response = client.responses.create(
    model="gpt-6-luna",
    input="""
    A user wants to redesign their living room.

    Their preference is:
    "I want something cozy and modern."

    Suggest 3 clearly different interior design directions.
    Keep each suggestion short and easy to understand.
    """
)

print(response.output_text)