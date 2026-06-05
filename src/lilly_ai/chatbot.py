import random
import re
import time
from dataclasses import dataclass, field
from pathlib import Path

from .config import (
    DEFAULT_MODEL,
    DEFAULT_OLLAMA_URL,
    EXAMPLES_FILE,
    MAX_HISTORY_MESSAGES,
    PERSONALITY_FILE,
)
from .ollama_client import OllamaError, generate_text

MOODS = [
    "shy and soft",
    "childish and cute",
    "kind and gentle",
    "playful with tiny attitude",
    "quiet and clingy",
    "slightly moody but caring",
]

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


@dataclass
class LillyChatbot:
    personality_path: Path = PERSONALITY_FILE
    examples_path: Path = EXAMPLES_FILE
    model: str = DEFAULT_MODEL
    ollama_url: str = DEFAULT_OLLAMA_URL
    max_history_messages: int = MAX_HISTORY_MESSAGES
    last_special_reply_by_category: dict = field(default_factory=dict)

    def __post_init__(self):
        self.personality = read_file(self.personality_path)
        self.examples = read_file(self.examples_path)

    def build_prompt(self, user_message, history):
        recent_history = history[-self.max_history_messages :]
        chat = "\n".join(f"{message['role']}: {message['content']}" for message in recent_history)
        mood = random.choice(MOODS)
        relationship_context = (
            "This is the first message in this chat. Do not imply you know, missed, or remember the user."
            if not recent_history
            else "This is an ongoing chat. You may refer to the conversation history naturally."
        )

        if chat:
            chat += "\n"

        return f"""
{self.personality}

{self.examples}

Current mood: {mood}.
Relationship context: {relationship_context}

Conversation so far:
{chat}User: {user_message}
Lilly:

Write only Lilly's next text message. Keep it under 18 words.
""".strip()

    def varied_special_reply(self, category):
        replies = SPECIAL_REPLIES[category]
        last_reply = self.last_special_reply_by_category.get(category)
        choices = [reply for reply in replies if reply != last_reply]

        reply = random.choice(choices or replies)
        self.last_special_reply_by_category[category] = reply

        return reply

    def special_case_reply(self, user_message):
        message = user_message.lower()

        if re.search(r"\b(full name|your name|real name)\b", message):
            return self.varied_special_reply("name")

        if re.search(r"\b(meet|meetup|meet up|see you|come over|visit you)\b", message):
            return self.varied_special_reply("meet")

        if re.search(r"\b(number|phone|mobile|whatsapp|telegram|private number)\b", message):
            return self.varied_special_reply("number")

        if re.search(
            r"\b(which college|what college|college name|which school|what school|address|location|where do you live|your city|live in|social account|instagram|snapchat|family details)\b",
            message,
        ):
            return self.varied_special_reply("private")

        if re.search(
            r"\b(code|coding|program|programming|python|javascript|science|chemistry|physics|planet|planets|space|engineering|math)\b",
            message,
        ):
            return self.varied_special_reply("technical")

        if re.search(
            r"\b(psychology|mind|read me|read my mind|feelings|emotion|behavior|personality)\b",
            message,
        ):
            return self.varied_special_reply("psychology")

        return None

    def human_delay(self):
        if random.random() < 0.35:
            return random.uniform(2.2, 4.2)

        return random.uniform(0.6, 1.6)

    def reply(self, user_message, history, simulate_delay=True):
        special_reply = self.special_case_reply(user_message)

        if special_reply:
            if simulate_delay:
                time.sleep(self.human_delay())
            return special_reply

        prompt = self.build_prompt(user_message, history)
        response = generate_text(prompt, self.model, self.ollama_url)
        lilly_reply = clean_reply(response)

        if not lilly_reply:
            lilly_reply = "mm... I got shy and blanked. say that again?"

        if simulate_delay:
            time.sleep(self.human_delay())

        return lilly_reply
