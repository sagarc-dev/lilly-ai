from src.lilly_ai.chatbot import LillyChatbot
from src.lilly_ai.ollama_client import OllamaError


def main():
    chatbot = LillyChatbot()
    history = []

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
            lilly_reply = chatbot.reply(user_message, history)
        except OllamaError as error:
            print("\nLilly:")
            print(f"mm... I can't connect to Ollama right now. ({error})")
            continue

        history.append({"role": "User", "content": user_message})
        history.append({"role": "Lilly", "content": lilly_reply})

        print("\nLilly:")
        print(lilly_reply)
        print()


if __name__ == "__main__":
    main()

