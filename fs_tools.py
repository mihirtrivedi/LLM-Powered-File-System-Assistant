import os
import json
from pathlib import Path
from datetime import datetime
import pypdf
import docx

def read_file(filepath: str) -> dict:
    """
    Read resume files (PDF, TXT, DOCX)
    Extract text content
    Return structured response with content and metadata
    """
    path = Path(filepath)
    if not path.exists():
        return {"error": f"File not found: {filepath}", "status": "failed"}

    try:
        content = ""
        ext = path.suffix.lower()
        
        if ext == ".txt":
            with open(path, "r", encoding="utf-8") as f:
                content = f.read()
        elif ext == ".pdf":
            reader = pypdf.PdfReader(path)
            content = "\n".join(page.extract_text() for page in reader.pages if page.extract_text())
        elif ext == ".docx":
            doc = docx.Document(path)
            content = "\n".join(paragraph.text for paragraph in doc.paragraphs)
        else:
            return {"error": f"Unsupported file type: {ext}", "status": "failed"}
            
        return {
            "status": "success",
            "content": content,
            "metadata": {
                "filename": path.name,
                "extension": ext,
                "size_bytes": path.stat().st_size,
                "modified_date": datetime.fromtimestamp(path.stat().st_mtime).isoformat()
            }
        }
    except Exception as e:
        return {"error": str(e), "status": "failed"}

def list_files(directory: str, extension: str = None) -> list:
    """
    List all files in a directory
    Filter by extension (e.g., .pdf, .txt)
    Return file metadata (name, size, modified date)
    """
    path = Path(directory)
    if not path.exists() or not path.is_dir():
        return [{"error": f"Directory not found: {directory}", "status": "failed"}]
        
    files_list = []
    try:
        for file in path.iterdir():
            if file.is_file():
                if extension and not file.suffix.lower() == extension.lower():
                    continue
                files_list.append({
                    "filename": file.name,
                    "size_bytes": file.stat().st_size,
                    "modified_date": datetime.fromtimestamp(file.stat().st_mtime).isoformat(),
                    "filepath": str(file.absolute())
                })
        return files_list
    except Exception as e:
        return [{"error": str(e), "status": "failed"}]

def write_file(filepath: str, content: str) -> dict:
    """
    Write content to file
    Create directories if needed
    Return success/failure status
    """
    path = Path(filepath)
    try:
        # Create directories if needed
        path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(path, "w", encoding="utf-8") as f:
            f.write(content)
            
        return {
            "status": "success",
            "message": f"Successfully wrote to {filepath}"
        }
    except Exception as e:
        return {"error": str(e), "status": "failed"}

def search_in_file(filepath: str, keyword: str) -> dict:
    """
    Search for keywords in file content
    Return matches with context (surrounding text)
    Case-insensitive search
    """
    # Read the file content first
    result = read_file(filepath)
    if result.get("status") == "failed":
        return result
        
    content = result.get("content", "")
    lines = content.split("\n")
    
    matches = []
    keyword_lower = keyword.lower()
    
    for i, line in enumerate(lines):
        if keyword_lower in line.lower():
            # Get some context (previous and next line if available)
            start_idx = max(0, i - 1)
            end_idx = min(len(lines), i + 2)
            context = "\n".join(lines[start_idx:end_idx])
            
            matches.append({
                "line_number": i + 1,
                "matched_text": line.strip(),
                "context": context.strip()
            })
            
    return {
        "status": "success",
        "keyword": keyword,
        "total_matches": len(matches),
        "matches": matches
    }
