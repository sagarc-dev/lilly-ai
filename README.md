# Lilly AI Web Chat

A local Streamlit web app for testing the Lilly chatbot with friends. The app runs in your browser, keeps chat history during the session, and sends messages to your local Ollama instance.

Architecture:

```text
User -> Streamlit Chat UI -> Python Backend -> Ollama -> Response
```

## Project Structure

```text
.
├── app.py
├── requirements.txt
├── prompts/
│   ├── personality.txt
│   └── examples.txt
├── src/
│   └── lilly_ai/
│       ├── chatbot.py
│       ├── config.py
│       └── ollama_client.py
├── scripts/
│   └── cli.py
└── data/
    ├── dialogs.txt
    └── dataset/
```

## Requirements

- Python 3.10+
- Ollama installed locally
- A model already pulled, for example:

```bash
ollama pull llama3.1:8b
```

Make sure Ollama is running:

```bash
ollama serve
```

## Run Locally

Install dependencies:

```bash
pip install -r requirements.txt
```

Start the Streamlit app on `localhost:8501`:

```bash
streamlit run app.py
```

Open:

```text
http://localhost:8501
```

## Share Publicly With Ngrok

Install ngrok from https://ngrok.com/download, then run:

```bash
ngrok http 8501
```

Ngrok will show a public forwarding URL. Share that URL with friends for testing.

Keep these in mind:

- Your computer must stay on.
- Streamlit must keep running.
- Ollama must keep running locally.
- Anyone with the ngrok URL can access the app while the tunnel is open.
- Do not expose private files, tokens, or personal information.

## Optional CLI Test

You can still test the chatbot in terminal:

```bash
python -m scripts.cli
```

## Configuration

Defaults are in `src/lilly_ai/config.py`:

- Model: `llama3.1:8b`
- Ollama URL: `http://localhost:11434/api/generate`
- Prompt files:
  - `prompts/personality.txt`
  - `prompts/examples.txt`

You can also change the model and Ollama URL from the Streamlit sidebar.
