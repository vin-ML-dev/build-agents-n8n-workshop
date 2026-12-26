# Day 4 Chat App (Streaming)

A simple Flask chat page for your n8n AI agent.

## 1. Get your Chat URL from n8n
1. Open the **When chat message received** node.
2. Turn on **Make Chat Publicly Available**. Set **Authentication** to **None**.
3. Chat trigger: **Options -> Response Mode -> Streaming response**. AI Agent: **Options -> Enable Streaming** on.
4. **Publish** the workflow.
5. Copy the **Chat URL**. It looks like `http://localhost:5678/webhook/your-id/chat`.

## 2. Run the app
```bash
pip install -r requirements.txt
python app.py
```
Open http://localhost:5000, paste the Chat URL and click **Start chat**.

## How it works
```
Browser  ->  Flask (/chat)  ->  n8n Chat URL  ->  AI Agent  ->  answer comes back in small pieces
```
Flask sends n8n three values:

| Value | Meaning |
|---|---|
| `action` | Always `sendMessage` |
| `sessionId` | Which conversation this is (used by Simple Memory) |
| `chatInput` | The student's message |

## Files
| File | What it does |
|---|---|
| `app.py` | Sends messages to n8n and returns the answer |
| `templates/index.html` | The page: URL screen and chat screen |
| `static/` | Libraries that show formatted answers safely |

## If you see "No answer from n8n"
1. Is n8n running, and is the URL correct?
2. Is the workflow published and the chat public?
3. Is Authentication set to None?
4. Look at the **Executions** tab in n8n, and at the error printed in the terminal.
