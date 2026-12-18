# JenChatBot

A rule-based personal assistant built with Flask, HTML, CSS and JavaScript.

## Project structure

```text
JenChatBot/
├── app.py
├── requirements.txt
├── README.md
├── templates/
│   └── index.html
└── static/
    ├── css/
    │   └── style.css
    └── js/
        └── script.js
```

## Requirements

- Python 3.9 or newer
- pip

## Installation

Open a terminal in the JenChatBot project folder.

Create and activate a virtual environment (recommended):

### Windows

```bash
py -m venv .venv
.venv\Scripts\activate
```

### macOS / Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

## Run the application

```bash
python app.py
```

Open this address in your browser:

http://127.0.0.1:5000

## API endpoints

- `GET /` — serves the chatbot page.
- `POST /chat` — receives a JSON message and returns a chatbot reply.
- `GET /health` — returns a basic application health status.

Example request body:

```json
{
  "message": "Hello"
}
```

Example response:

```json
{
  "reply": "Hello! Welcome to JenChatBot. How can I help you today?"
}
```

## Notes

- The chatbot uses predefined, rule-based responses. It is not connected to an AI model.
- The calculator evaluates permitted arithmetic operations without using `eval()`.
- Chat messages are not stored in a database; refreshing the page clears the visible conversation.
- Debug mode is enabled for local development. Turn it off before deploying publicly.
