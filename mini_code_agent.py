import os
import subprocess
import json
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()  # loads variables from .env into the environment

client = OpenAI()  # reads OPENAI_API_KEY automatically from the environment
MODEL = "gpt-6.1-terra"
SYSTEM_PROMPT = """You are a coding agent running in the user's terminal. You can list files, read files, write files and run shell commands. Use your tools to complete the user's task, then briefly summarize whay you did. The working directory is the folder the user lauched you from."""

messages=[]

def list_files(path="."):
    try:
        entries =[]
        for entry in os.scandir(path):
            entries.append(entry.name+("/" if entry.is_dir() else ""))
        return "\n".join(sorted(entries)) or "No files found."
    except FileNotFoundError:
        return f"Error: The directory at '{path}' was not found."
    
def read_file(path):
    try:
        with open(path, 'r', encoding='utf-8') as file:
            return file.read()
    except FileNotFoundError:
        return f"Error: The file at '{path}' was not found."

def write_file (path,content):
    try:
        with open(path, 'w', encoding='utf-8') as file:
            file.write(content)
        return f"Successfully wrote to '{path}'."
    except Exception as e:
        return f"Error writing to '{path}': {str(e)}"

def run_command(command):
    try:
        answer = input(f"Agent wants to run the command: {command}\nDo you want to proceed? (y/n): ")
        if answer.strip().lower() != 'y':
            return "Command execution cancelled by user."
        result = subprocess.run(command, shell=True, capture_output=True, text=True,timeout=120)
        output = (result.stdout + result.stderr).strip()
        return output 
    except Exception as e:
        return f"Error executing command: {str(e)}"

TOOLS ={
    "list_files": list_files,
    "read_file": read_file,
    "write_file": write_file,
    "run_command": run_command
}  

TOOL_SCHEMAS=[
     {"type": "function",
         "function":{
              "name": "list_files",
                 "description": "List all files and directories in a given path",
                 "parameters": {
                     "type": "object",
                     "properties": {
                         "path": {
                             "type": "string",
                             "description": "Path of the directory to list"
                         }
                     },
                     "required": ["path"]
                 }
            } 
    },
    {"type": "function",
    "function":{
          "name": "read_file",
            "description": "Read a text file and return its contents",
            "parameters": {
                "type": "object",
                "properties": {
                    "path": {
                        "type": "string",
                        "description": "Path of the file to read"
                    }
                },
                "required": ["path"]
            }
      } 
    },
    {"type": "function",
        "function":{
              "name": "write_file",
                "description": "Write content to a text file",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "path": {
                            "type": "string",
                            "description": "Path of the file to write"
                        },
                        "content": {
                            "type": "string",
                            "description": "Content to write to the file"
                        }
                    },
                    "required": ["path", "content"]
                }
        } 
    },
    {"type": "function",
        "function":{
              "name": "run_command",
                "description": "Run a shell command and return its output",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "command": {
                            "type": "string",
                            "description": "Shell command to run"
                        }
                    },
                    "required": ["command"]
                }
        } 
    },
]

messages=[]

def run_tool(tool_call):
    name = tool_call.fuction.name
    args = json.loads(tool_call.function.arguments)
    print(f"Agent is calling tool: {name} with arguments: {args}")
    try:
        return str(TOOLS[name](**args))
    except Exception as e:
        return f"Error executing tool '{name}': {str(e)}"

def run_agent(messages):
    while True:
        response = client.chat.completions.create(
            model=MODEL,
            messages=messages,
            functions=TOOL_SCHEMAS,
            function_call="auto"
        )
        message = response.choices[0].message
        messages.append(message)

        if not message.tool_calls:
            return message.content
        for tool_call in message.tool_calls:
            tool_response = run_tool(tool_call)
            messages.append({"role": "tool", "tool_call_id": tool_call.name, "content": tool_response})

def main():
    print("Welcome to the Mini Code Agent! Type 'exit' to quit.")
    messages.append({"role": "system", "content": SYSTEM_PROMPT})

    while True:
        user_input = input("You: ")
        if user_input.strip().lower() in ("exit", "quit"):
            print("Exiting the Mini Code Agent. Goodbye!")
            break
        messages.append({"role": "user", "content": user_input})
        agent_response = run_agent(messages)
        print(f"Agent: {agent_response}")

if __name__ == "__main__":
    main()