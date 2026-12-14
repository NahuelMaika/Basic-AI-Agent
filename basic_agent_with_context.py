from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()  # loads variables from .env into the environment

client = OpenAI()  # reads OPENAI_API_KEY automatically from the environment

messages=[]
while True:
    user_input = input("You: ")
    if user_input.strip().lower() in ("exit", "quit"):
        break
    messages.append({"role": "user", "content": user_input})

    response = client.chat.completions.create(
        model="gpt-6.1-terra",
        messages=messages,
    )

    reply = response.choices[0].message.content
    messages.append({"role": "assistant", "content": reply})
    print("Agent: ", reply)
