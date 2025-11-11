# services/summarization_service.py
from models.model_loader import ollama_generate

SUMMARIZER_MODEL = "mistral"  # Using Mistral for now (Pegasus replacement)

def summarize_codebase(code_files: dict) -> dict:
    """
    Summarizes each source file using Mistral.
    Input: {filename: code_text}
    Output: {filename: summary_sentence}
    """
    summaries = {}

    for filename, code in code_files.items():
        prompt = f"""You are a senior software engineer.
Summarize the following source file in one concise sentence (max 25 words).
Describe what it *does* — not how it works.

File name: {filename}
Code:
\"\"\"{code[:1500]}\"\"\"  # Keep it short for speed

Return only the summary sentence.
"""
        try:
            summary = ollama_generate(SUMMARIZER_MODEL, prompt, temperature=0.2)
            summaries[filename] = summary.replace("\n", " ").strip()
        except Exception as e:
            summaries[filename] = f"Summary error: {e}"

    return summaries
