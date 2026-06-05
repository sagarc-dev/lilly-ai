import json
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


class OllamaError(RuntimeError):
    """Raised when the local Ollama backend cannot be reached."""


def generate_text(prompt, model, ollama_url, timeout=120):
    payload = json.dumps(
        {
            "model": model,
            "prompt": prompt,
            "stream": False,
            "options": {
                "temperature": 0.95,
                "top_p": 0.9,
                "repeat_penalty": 1.12,
                "num_predict": 45,
                "stop": ["\nUser:", "\nLilly:"],
            },
        }
    ).encode("utf-8")

    request = Request(
        ollama_url,
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    try:
        with urlopen(request, timeout=timeout) as response:
            data = json.loads(response.read().decode("utf-8"))
    except (HTTPError, URLError, TimeoutError) as error:
        raise OllamaError(str(error)) from error

    return data.get("response", "")

