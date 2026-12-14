from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()  # loads variables from .env into the environment

client = OpenAI()  # reads OPENAI_API_KEY automatically from the environment

response = client.chat.completions.create(
    model="gpt-6.1-terra",
    messages=[
      {
        "role": "user",
        "content": "Explain what an AI Agent is in one sentence"
      }
    ],
)

print(response.choices[0].message.content)
