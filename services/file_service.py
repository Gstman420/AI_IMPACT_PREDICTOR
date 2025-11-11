# services/file_service.py
import zipfile
import os
import tempfile

def extract_and_read_files(uploaded_file):
    """Extracts uploaded ZIP and summarizes code files"""
    if uploaded_file is None:
        return {"error": "No file uploaded"}

    # Create a temporary directory to extract files
    temp_dir = tempfile.mkdtemp()
    zip_path = os.path.join(temp_dir, uploaded_file.filename)

    # Save uploaded zip
    with open(zip_path, "wb") as f:
        f.write(uploaded_file.file.read())

    # Extract zip
    with zipfile.ZipFile(zip_path, "r") as zip_ref:
        zip_ref.extractall(temp_dir)

    summaries = {}
    for root, _, files in os.walk(temp_dir):
        for file in files:
            if file.endswith((".py", ".java", ".cpp", ".c", ".js")):
                file_path = os.path.join(root, file)
                try:
                    with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                        code = f.read()
                        summaries[file] = summarize_code(code)
                except Exception as e:
                    summaries[file] = f"Error reading file: {e}"

    return summaries


def summarize_code(code):
    """Simple heuristic to summarize what a file might be doing"""
    code_lower = code.lower()
    if "login" in code_lower:
        return "Handles login or authentication logic."
    elif "db" in code_lower or "sql" in code_lower:
        return "Handles database or data retrieval logic."
    elif "api" in code_lower:
        return "Defines or interacts with APIs."
    elif "class" in code_lower:
        return "Contains class definitions, likely object logic."
    elif "import" in code_lower:
        return "Imports dependencies, setup, or configuration."
    else:
        return "General code logic, likely utility or helper file."
