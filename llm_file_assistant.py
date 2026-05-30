import os
import json
from groq import Groq
from dotenv import load_dotenv
from fs_tools import read_file, list_files, write_file, search_in_file

# Load environment variables
load_dotenv()

# Define tools schema for Groq API
tools = [
    {
        "type": "function",
        "function": {
            "name": "read_file",
            "description": "Read resume files (PDF, TXT, DOCX) and extract text content and metadata.",
            "parameters": {
                "type": "object",
                "properties": {
                    "filepath": {
                        "type": "string",
                        "description": "The absolute or relative path to the file to be read. Use forward slashes (/) for all OS paths."
                    }
                },
                "required": ["filepath"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "list_files",
            "description": "List all files in a directory, optionally filtered by extension. Returns file metadata.",
            "parameters": {
                "type": "object",
                "properties": {
                    "directory": {
                        "type": "string",
                        "description": "The directory path to list files from. If the user mentions a 'resumes' folder or does not specify a clear path, default this parameter strictly to 'resumes'."
                    },
                    "extension": {
                        "type": ["string", "null"],
                        "description": "Optional single file extension to filter by (e.g., '.pdf', '.txt'). Leave blank or pass null if the user asks to see all files."
                    }
                },
                "required": ["directory"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "write_file",
            "description": "Write text content to a file. Creates necessary directories if they don't exist.",
            "parameters": {
                "type": "object",
                "properties": {
                    "filepath": {
                        "type": "string",
                        "description": "The path to the file to write to. Use forward slashes (/) for all OS paths."
                    },
                    "content": {
                        "type": "string",
                        "description": "The text content to write into the file."
                    }
                },
                "required": ["filepath", "content"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "search_in_file",
            "description": "Search for a keyword in a file's content (case-insensitive) and return matches with surrounding context.",
            "parameters": {
                "type": "object",
                "properties": {
                    "filepath": {
                        "type": "string",
                        "description": "The path to the file to search in. Use forward slashes (/) for all OS paths."
                    },
                    "keyword": {
                        "type": "string",
                        "description": "The keyword or phrase to search for."
                    }
                },
                "required": ["filepath", "keyword"]
            }
        }
    }
]

def execute_function_call(name: str, arguments: dict):
    """Execute the corresponding local function based on the tool call"""
    if name == "read_file":
        return read_file(arguments["filepath"])
    elif name == "list_files":
        return list_files(arguments["directory"], arguments.get("extension"))
    elif name == "write_file":
        return write_file(arguments["filepath"], arguments["content"])
    elif name == "search_in_file":
        return search_in_file(arguments["filepath"], arguments["keyword"])
    else:
        return {"error": f"Unknown function: {name}"}

class LLMAssistant:
    def __init__(self):
        api_key = os.environ.get("GROQ_API_KEY")
        if not api_key:
            print("Warning: GROQ_API_KEY variable not found in your .env file.")
        
        self.client = Groq(api_key=api_key) if api_key else Groq()
        
        self.system_message = {
            "role": "system", 
            "content": (
                "You are a helpful file assistant that manages files, including resumes. "
                "Use the provided tools to interact with the file system to answer the user's queries. "
                "You can read files, list directories, write files, and search within files.\n\n"
                "CRITICAL OPERATIONAL RULES:\n"
                "1. Always use standard forward slashes (/) for file paths. Do not use backslashes (\\).\n"
                "2. Unless explicitly specified with an absolute path, assume the targeted folder is 'resumes'."
            )
        }
        self.conversation_history = []

    def chat(self, user_prompt: str):
        """Process user queries securely with a complete sequential payload loop map"""
        self.conversation_history.append({"role": "user", "content": user_prompt})
        
        try:
            while True:
                # TOKEN SAVER CONTEXT WINDOW: Keeps system rules and chops heavy redundant tool outputs
                active_messages = [self.system_message] + self.conversation_history[-6:]
                
                response = self.client.chat.completions.create(
                    model="llama-3.3-70b-versatile",  
                    messages=active_messages,
                    tools=tools,
                    tool_choice="auto"
                )
                
                response_message = response.choices[0].message
                
                if response_message.tool_calls:
                    # Append the complete, unaltered tool request structure directly to history
                    self.conversation_history.append(response_message)
                    
                    # Process EVERY tool request generated by the 70B model sequentially
                    for tool_call in response_message.tool_calls:
                        function_name = tool_call.function.name
                        try:
                            function_args = json.loads(tool_call.function.arguments)
                        except json.JSONDecodeError:
                            function_args = {}
                        
                        # Direct sanitation patch for paths
                        if "filepath" in function_args and isinstance(function_args["filepath"], str):
                            function_args["filepath"] = function_args["filepath"].replace("\\", "/")
                        if "directory" in function_args and isinstance(function_args["directory"], str):
                            function_args["directory"] = function_args["directory"].replace("\\", "/")
                            
                        print(f"\n[Assistant is executing tool: {function_name}(**{function_args})]")
                        
                        # Fire backend tool execution
                        function_response = execute_function_call(function_name, function_args)
                        
                        # Map tool output back using the strict required tool_call_id
                        self.conversation_history.append({
                            "role": "tool",
                            "tool_call_id": tool_call.id,
                            "name": function_name,
                            "content": json.dumps(function_response)
                        })
                        
                else:
                    self.conversation_history.append(response_message)
                    return response_message.content
                
        except Exception as e:
            return f"An error occurred: {str(e)}"

if __name__ == "__main__":
    print("Welcome to the LLM File Assistant (Powered by Llama-3.3-70b)!")
    print("Type 'exit' or 'quit' to close the assistant.")
    
    assistant = LLMAssistant()
    
    while True:
        try:
            user_input = input("\nEnter your query: ")
        except (KeyboardInterrupt, EOFError):
            print("\nGoodbye!")
            break
            
        if user_input.lower() in ['exit', 'quit']:
            print("Goodbye!")
            break
        
        if not user_input.strip():
            continue
            
        print("\nAssistant is thinking...")
        reply = assistant.chat(user_input)
        print(f"\nAssistant: {reply}")
