import json
import random
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

MODEL = "llama3.1:8b"
OLLAMA_URL = "http://localhost:11434/api/generate"
MAX_HISTORY_MESSAGES = 16
MOODS = [
    "shy and soft",
    "childish and cute",
    "kind and gentle",
    "playful with tiny attitude",
    "quiet and clingy",
    "slightly moody but caring",
]


def read_file(path):
    with open(path, "r", encoding="utf-8") as file:
        return file.read().strip()


personality = read_file("personality.txt")
examples = read_file("girlfriend.txt")
history = []


def build_prompt(user_message):
    recent_history = history[-MAX_HISTORY_MESSAGES:]
    chat = "\n".join(f"{role}: {message}" for role, message in recent_history)
    mood = random.choice(MOODS)

    if chat:
        chat += "\n"

    return f"""
{personality}

{examples}

Current mood: {mood}.

Conversation so far:
{chat}User: {user_message}
Lilly:

Write only Lilly's next text message. Keep it under 18 words.
""".strip()


def clean_reply(text):
    reply = text.strip()

    for marker in ("\nUser:", "\nLilly:", "\nAssistant:", "\nAI:"):
        if marker in reply:
            reply = reply.split(marker, 1)[0].strip()

    if reply.lower().startswith("lilly:"):
        reply = reply.split(":", 1)[1].strip()

    words = reply.split()
    if len(words) > 24:
        reply = " ".join(words[:24]).rstrip(".,;:")

    return reply


def ask_ollama(prompt):
    payload = json.dumps(
        {
            "model": MODEL,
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
        OLLAMA_URL,
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    with urlopen(request, timeout=120) as response:
        return json.loads(response.read().decode("utf-8"))


print("Chat with Lilly. Type 'exit', 'quit', 'bye', or 'stop' to end.\n")

while True:
    user_message = input("User: ").strip()

    if not user_message:
        continue

    if user_message.lower() in {"exit", "quit", "bye", "stop"}:
        print("\nLilly:")
        print("okay... come back later, yeah?")
        break

    try:
        response = ask_ollama(build_prompt(user_message))
    except (HTTPError, URLError, TimeoutError) as error:
        print("\nLilly:")
        print(f"mm... I can't connect to Ollama right now. ({error})")
        continue

    lilly_reply = clean_reply(response.get("response", ""))

    if not lilly_reply:
        lilly_reply = "mm... I got shy and blanked for a second. Say that again?"

    history.append(("User", user_message))
    history.append(("Lilly", lilly_reply))

    print("\nLilly:")
    print(lilly_reply)
    print()
