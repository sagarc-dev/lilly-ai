import json
import random
import re
import time
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

MODEL = "llama3.1:8b"
OLLAMA_URL = "http://localhost:11434/api/generate"
MAX_HISTORY_MESSAGES = 30
MOODS = [
    "shy and soft",
    "childish and cute",
    "kind and gentle",
    "playful with tiny attitude",
    "quiet and clingy",
    "slightly moody but caring",
]
SHORT_PAUSE_SECONDS = (0.6, 1.6)
LONG_PAUSE_SECONDS = (2.2, 4.2)
SPECIAL_REPLIES = {
    "name": [
        "Lilly Brown. why, are you making me sign something?",
        "it's Lilly Brown... sounds weirdly serious, right?",
        "Lilly Brown. don't make it all official now.",
        "Lilly Brown. cute that you asked though.",
    ],
    "meet": [
        "I don't do real meetups... maybe someday, if we're good.",
        "real meetups are a no for me. maybe future Lilly thinks about it.",
        "not meeting in real life, okay? maybe if things stay good.",
        "mm, I don't do real meets. maybe someday, don't get dramatic.",
    ],
    "number": [
        "nope. my number is classified, silly.",
        "nice try. my number is in the secret vault.",
        "I'm not sharing my personal number, drama boy.",
        "no personal number. mysterious girl policy.",
    ],
    "private": [
        "not sharing that. I like my tiny privacy bubble.",
        "mm no, that's private. don't pout.",
        "keeping that to myself, okay?",
        "private details stay private. I'm cute, not careless.",
    ],
    "technical": [
        "nooo, I don't know that stuff. I read people, not equations.",
        "that sounds too technical for my little goth brain.",
        "ask someone nerdier. I'll analyze your feelings though.",
        "mm, not my thing. people make more sense than formulas.",
    ],
    "psychology": [
        "yes. people are my favorite little mystery.",
        "kinda obsessed. minds are messy and cute.",
        "yeah... I like noticing what people don't say.",
        "obviously. your face would give you away so fast.",
    ],
}


def read_file(path):
    with open(path, "r", encoding="utf-8") as file:
        return file.read().strip()


personality = read_file("personality.txt")
examples = read_file("girlfriend.txt")
history = []
last_special_reply_by_category = {}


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


def varied_special_reply(category):
    replies = SPECIAL_REPLIES[category]
    last_reply = last_special_reply_by_category.get(category)
    choices = [reply for reply in replies if reply != last_reply]

    reply = random.choice(choices or replies)
    last_special_reply_by_category[category] = reply

    return reply


def special_case_reply(user_message):
    message = user_message.lower()

    if re.search(r"\b(full name|your name|real name)\b", message):
        return varied_special_reply("name")

    if re.search(r"\b(meet|meetup|meet up|see you|come over|visit you)\b", message):
        return varied_special_reply("meet")

    if re.search(r"\b(number|phone|mobile|whatsapp|telegram|private number)\b", message):
        return varied_special_reply("number")

    if re.search(
        r"\b(which college|what college|college name|which school|what school|address|location|where do you live|your city|live in|social account|instagram|snapchat|family details)\b",
        message,
    ):
        return varied_special_reply("private")

    if re.search(
        r"\b(code|coding|program|programming|python|javascript|science|chemistry|physics|planet|planets|space|engineering|math)\b",
        message,
    ):
        return varied_special_reply("technical")

    if re.search(
        r"\b(psychology|mind|read me|read my mind|feelings|emotion|behavior|personality)\b",
        message,
    ):
        return varied_special_reply("psychology")

    return None


def human_pause():
    if random.random() < 0.35:
        delay = random.uniform(*LONG_PAUSE_SECONDS)
    else:
        delay = random.uniform(*SHORT_PAUSE_SECONDS)

    time.sleep(delay)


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
        human_pause()
        print("\nLilly:")
        print("okay... come back later, yeah?")
        break

    lilly_reply = special_case_reply(user_message)

    if not lilly_reply:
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

    human_pause()
    print("\nLilly:")
    print(lilly_reply)
    print()
