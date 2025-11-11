import requests

OLLAMA_URL = "http://localhost:11434/api/generate"

def ollama_generate(model: str, prompt: str, temperature: float = 0.3):
    """
    Sends a prompt to the local Ollama server and returns the model's response.
    Works with Mistral and DeepSeek-Coder models.
    """
    payload = {
        "model": model,
        "prompt": prompt,
        "temperature": temperature,
        "stream": False
    }
    response = requests.post(OLLAMA_URL, json=payload, timeout=200)
    response.raise_for_status()
    data = response.json()
    return data.get("response", "").strip()
