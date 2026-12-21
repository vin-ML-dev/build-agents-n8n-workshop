# 🎓 MLOps Interview Preparation Assistant — n8n AI Agent (Final Project)

An AI agent built in **n8n** that helps students prepare for **MLOps interviews**: it builds personalized roadmaps, suggests topics, answers technical questions simply, generates interview Q&A, explains concepts with examples, finds learning resources on the web, and remembers the conversation.

---

## 1. Features → How They Are Built

| # | Requirement | How the agent does it |
|---|---|---|
| 1 | Guide students on MLOps interview prep | System message: interview rounds, tips, common mistakes |
| 2 | Personalized preparation roadmaps | Asks level, target role, time → week-by-week plan |
| 3 | Suggest important MLOps topics | Built-in priority topic list in system message |
| 4 | Answer technical questions simply | Answer-style rules: 2–5 sentences, no jargon |
| 5 | Generate interview questions with answers | Numbered Q&A with difficulty labels |
| 6 | Explain concepts with simple examples | Definition → real-life analogy → MLOps example |
| 7 | Search the web for learning resources | **Web Search (Tavily)** tool |
| 8 | Remember conversations & follow-ups | **Simple Memory** (last 10 exchanges) |

---

## 2. Architecture

```
            ┌──────────────────────────────┐
 Student ──▶│ When chat message received   │  (Hosted chat page / embedded web page)
            └──────────────┬───────────────┘
                           ▼
            ┌──────────────────────────────┐
            │   AI Agent: MLOps Interview  │◀── System Message (all behaviour rules)
            │     Preparation Assistant    │
            └──┬─────────┬─────────┬───────┘
               │         │         │
   Chat Model  │  Memory │   Tools │
               ▼         ▼         ▼
     OpenAI gpt-4o-mini  Simple    ├─ Wikipedia          → concept definitions
                         Memory    └─ Web Search (Tavily) → resources, latest info
```

| Node | Type | Purpose |
|---|---|---|
| When chat message received | Chat Trigger | Receives the student's message |
| MLOps Interview Preparation Assistant | AI Agent | Decides what to do; follows system message |
| OpenAI Chat Model | gpt-4o-mini, temperature 0.4 | The "brain" |
| Simple Memory | Window buffer, 10 | Remembers student details & earlier answers |
| Wikipedia | Tool | Background definitions |
| Web Search (Tavily) | HTTP Request Tool → Tavily API | Courses, docs, tutorials, recent info |

---

## 3. Project Files

| File | What it is |
|---|---|
| `MLOps-Interview-Prep-Assistant.workflow.json` | The n8n workflow — import this |
| `system-prompt.txt` | The agent's system message (readable copy) |
| `index.html` | Full-screen chat web page for students |
| `test-cases.md` | Test plan to verify every feature |
| `README.md` | This file |

---

## 4. Setup (≈10 minutes)

### Step 1 — Get API keys
- **OpenAI:** platform.openai.com → API keys (account needs credit)
- **Tavily:** app.tavily.com → copy your key (`tvly-...`, free plan available)

### Step 2 — Import the workflow
n8n → **Create Workflow** → **⋯ menu → Import from File** → choose `MLOps-Interview-Prep-Assistant.workflow.json`

### Step 3 — Add credentials
1. **OpenAI Chat Model** node → Credential → **Create new** → paste OpenAI key.
2. **Web Search (Tavily)** node → Credential for **Header Auth** → **Create new**:
   - **Name:** `Authorization`
   - **Value:** `Bearer tvly-YOUR_KEY`

> 💡 Already using the Tavily node in n8n? You can delete *Web Search (Tavily)* and attach your Tavily tool node instead — keep a similar tool description.

### Step 4 — Test inside n8n
Click **Open chat** (bottom of canvas) and try:
```
I'm a beginner, target MLOps Engineer, 6 weeks, 2 hours a day. Make my roadmap.
```

### Step 5 — Publish
**Save → Publish.** The Chat Trigger is set to **Hosted Chat**, so its **Chat URL** opens a full-page chat.

---

## 5. Student Web Page (optional, looks like a real product)

1. In **When chat message received** → **Mode: Embedded Chat** → **Options → Allowed Origins (CORS):** `*`
2. Publish, copy the **Chat URL**.
3. Open `index.html` in a text editor → replace `PASTE_YOUR_CHAT_URL_HERE` with the URL.
4. Double-click `index.html` to open it in a browser.

| n8n runs on | Students can open it? |
|---|---|
| n8n Cloud | ✅ from any device |
| Laptop (localhost) | ❌ only on your laptop — show on projector |
| Laptop + `ngrok http 5678` | ✅ via the ngrok link |

---

## 6. Demo Script (5 minutes, for presentation)

| Step | Type this | Shows |
|---|---|---|
| 1 | `Hi` | Friendly reply, no tools |
| 2 | `I want to prepare for MLOps interviews` | Agent asks level, role, time |
| 3 | `Beginner, MLOps Engineer, 6 weeks, 2 hrs/day` | Personalized roadmap |
| 4 | `What are the most important MLOps topics?` | Topic suggestions |
| 5 | `Explain data drift with a simple example` | Concept + analogy |
| 6 | `Give me 5 Docker interview questions with answers` | Q&A generation |
| 7 | `Make question 3 harder` | **Memory** (follow-up) |
| 8 | `Find free courses to learn MLflow` | **Tavily** web search with real links |
| 9 | `What is Kubernetes?` | **Wikipedia** tool |
| 10 | Open **Executions** tab in n8n | Show which tool ran for each message |

---

## 7. Model Settings Explained

| Setting | Value | Why |
|---|---|---|
| Model | gpt-4o-mini | Cheap, fast, good at tool use |
| Temperature | 0.4 | Mostly consistent, slightly creative for examples |
| Memory window | 10 | Enough to remember level/role/time during a session |
| Max iterations | 6 | Lets the agent call tools a few times, prevents loops |
| Tavily max_results | 5 | Enough resources without long replies |

---

## 8. Limitations & Future Improvements

**Limitations**
- Simple Memory resets when n8n restarts and isn't shared across devices.
- Resource quality depends on web search results.
- No login — anyone with the URL uses your API credits.

**Future improvements**
- Postgres / Redis memory for permanent history per student.
- Save roadmaps to Google Sheets and email them (Gmail node).
- Mock-interview mode: agent asks one question at a time and scores answers.
- Daily study reminders via Telegram (Schedule Trigger).
- RAG over a curated MLOps notes PDF (vector store tool).
- Authentication on the chat page.

---

## 9. Troubleshooting

| Problem | Fix |
|---|---|
| "Credentials not found" | Re-select credentials in OpenAI and Tavily nodes |
| Tavily 401 error | Header value must be `Bearer tvly-...` (with the word Bearer) |
| Agent never searches | Ask with "find / latest / resources"; check tool description |
| Agent forgets details | Check Simple Memory is connected; same chat session |
| Chat URL doesn't work | Workflow must be **Published** |
| Web page shows error | Mode must be **Embedded Chat**, CORS `*`, correct URL |
| Roadmap without asking questions | Fine if details were given; otherwise strengthen rule in system message |
