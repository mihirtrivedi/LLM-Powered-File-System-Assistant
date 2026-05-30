# LLM File Assistant

A Python-based AI assistant that uses Large Language Model (LLM) function calling to perform file system operations programmatically. It can parse resumes, read directories, write files, and search file content interactively.

## Features
- **Read Files**: Extract text from `.txt`, `.pdf`, and `.docx` files.
- **List Files**: Browse directory contents with optional extension filtering.
- **Write Files**: Automatically create files and parent directories.
- **Search Content**: Perform case-insensitive keyword searches with surrounding context extraction.
- **LLM Integration**: Chat naturally with the AI to perform complex workflows (e.g., reading all files in a folder and creating a summarized document).

## Setup Instructions

1. **Prerequisites**
   - Python 3.8+ installed.
   - An OpenAI API Key.

2. **Install Dependencies**
   Navigate to the project directory and install the required packages:
   ```bash
   pip install -r requirements.txt
   ```

3. **Environment Variables**
   Create a `.env` file in the root directory of the project and add your OpenAI API key:
   ```env
   OPENAI_API_KEY=your_openai_api_key_here
   ```

## Usage

Start the interactive assistant by running:
```bash
python llm_file_assistant.py
```

### Example Queries to Try:
- "List all files in the resumes folder."
- "Read all resumes in the resumes folder."
- "Find resumes mentioning Python experience."
- "Read the resume of Jane Smith and create a summary file called jane_summary.txt."

## Project Structure
- `fs_tools.py`: Core file system operations and parsing tools.
- `llm_file_assistant.py`: OpenAI API integration with the tool calling schema and execution logic.
- `requirements.txt`: Required Python dependencies.
- `resumes/`: Folder containing dummy resume data for testing the assistant.
