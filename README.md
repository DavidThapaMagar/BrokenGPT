# CONTRA (BrokenGPT)

CONTRA is a sarcastic AI debate opponent. Give it an argument and it pushes back with short, witty comebacks, demands evidence and points out flawed reasoning. It still admits when you make a good point.

The web app runs as **BrokenGPT**, a chat window styled like a 1994 desktop program.

## Features

- Debates you in a sarcastic persona (expect casual profanity)
- Retro chat interface built with plain HTML, CSS and JavaScript
- Limits each session to 40 arguments, with a "fatal error" screen when you run out
- Caps each message at 500 characters
- Checks every request on the server before it reaches the model
- Includes a terminal version for chatting without a browser

## Tech stack

- **Backend:** Python, Flask
- **AI:** [Groq](https://groq.com) API, model `openai/gpt-oss-120b`
- **Frontend:** HTML, CSS and JavaScript, with no framework

## Project structure

```
BrokenGPT/
├── app.py              # Flask web server and /chat API
├── main.py             # Terminal chat version
├── models.py           # Lists the models available on your Groq account
├── requirements.txt
├── static/
│   ├── script.js       # Chat logic on the page
│   └── style.css       # Retro styling
└── templates/
    └── index.html      # Chat page
```

## Getting started

### 1. Clone the repository

```bash
git clone https://github.com/DavidThapaMagar/BrokenGPT.git
cd BrokenGPT
```

### 2. Create a virtual environment and install dependencies

```bash
python3 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 3. Add your Groq API key

Get a free key at [console.groq.com](https://console.groq.com), then create a file named `.env` in the project folder:

```
GROQ_API_KEY=your_api_key_here
```

`.env` is listed in `.gitignore`, so your key is never committed.

### 4. Run it

**Web app:**

```bash
python app.py
```

Open http://localhost:8000 in your browser.

**Terminal version:**

```bash
python main.py
```

Type `exit` to quit.

## API

`POST /chat`

The request holds the whole conversation. Roles must alternate, starting and ending with `user`:

```json
{
  "messages": [
    { "role": "user", "content": "Pineapple belongs on pizza." }
  ]
}
```

Response:

```json
{
  "reply": "...",
  "remaining_turns": 39
}
```

When the 40-argument limit is reached, the server returns HTTP `429` with `"session_limit": true`.

## Configuration

These values are set at the top of the `/chat` section in `app.py`:

| Setting              | Default | Description                         |
|----------------------|---------|-------------------------------------|
| `MAX_TURNS`          | `40`    | Most user messages per session      |
| `MAX_MESSAGE_LENGTH` | `500`   | Most characters per user message    |

To change CONTRA's personality, edit `SYSTEM_PROMPT` in `app.py`.

## Note

CONTRA is meant for fun. It roasts arguments, not people, and it stops roasting if you ask.
