import json
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()  # loads variables from .env into the environment

client = OpenAI()  # reads OPENAI_API_KEY automatically from the environment

def read_file(file_path):
    try:
        with open(file_path, 'r', encoding='utf-8') as file:
            return file.read()
    except FileNotFoundError:
        return f"Error: The file at '{file_path}' was not found."

TOOL_SCHEMAS=[
    {"type": "function",
     "function":{
          "name": "read_file",
             "description": "Read a text file and return its contents",
             "parameters": {
                 "type": "object",
                 "properties": {
                     "file_path": {
                         "type": "string",
                         "description": "Path of the file to read"
                     }
                 },
                 "required": ["file_path"]
             }
     }
   
}]

messages=[{"role":"user","content":"Can you read notes.txt and summarize it for me?"}]

while True:
    response = client.chat.completions.create(
        model="gpt-6.1-terra",
        messages=messages,
        tools=TOOL_SCHEMAS,
    )
    
    reply = response.choices[0].message
    messages.append(reply) #Already has role and content, so we can append it directly

    if not reply.tool_calls:
        print("Agent: ", reply.content)
        break
    for tool_call in reply.tool_calls:
        args = json.loads(tool_call.function.arguments)
        print(f"Agent is calling tool: read_file:({args})")

        result = read_file(**args)

        messages.append({"role": "tool", "tool_call_id": tool_call.id, "content": result})