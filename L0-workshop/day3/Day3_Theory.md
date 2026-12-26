# Day 3: AI Agents and Workflow Automation

**Agentic AI Bootcamp: From Zero to AI Agent Builder**
Day 3 of 4 | You only need basic Python. No AI/ML knowledge needed.

---

## Quick recap of Day 2

- **System prompt** = the agent's job description (role, rules, tool usage, style).
- **Memory** = saving past messages and sending them back to the LLM every time.
- **Wikipedia** 📚 for general knowledge, **Web Search** 🌐 for fresh information.
- We built a **Smart AI Research Assistant** that remembers and searches.

### But our agent still has one big limit 😕

It can **talk**, **remember** and **search**, but it can't **do work in our apps**.

```
You:   Add "Submit project report" to my task list, due Friday.
Agent: Sure! Here's how you can add it to your list...   ❌ (it only gives advice)
```

> 🎯 **Today we connect our agent to a real app (Google Sheets)**, so it can **save, read and manage tasks** for us automatically.

---

## What we will learn today

1. What **workflow automation** is
2. **Traditional automation vs AI-powered automation**
3. What an **API** is, with simple examples
4. How n8n **connects to external apps**
5. How to use **Google Sheets** with n8n
6. How AI **extracts useful information** from normal sentences
7. How an AI agent **reads and writes data**
8. Building the **AI Task Management Assistant** 🎉

> 💡 **Today's big idea in one line:**
> Day 1 gave the agent a **brain** and **hands**. Day 2 gave it **memory** and **eyes on the internet**. Today it gets a **job in the real world**: working inside your apps.

---

## Part 1: What is workflow automation?

### Simple definition

**Workflow automation** = making a computer do a **series of steps automatically**, so you don't have to do them by hand.

- **Workflow** = a list of steps done in order
- **Automation** = the computer does them for you

### Everyday example: a morning routine ☀️

Manual way:
1. Wake up
2. Check the weather app
3. Check your calendar
4. Write a to-do list

Automated way:
> Every morning at 7 AM, a workflow **checks the weather + your calendar** and **sends you a summary** on WhatsApp/email. You do nothing!

### Python analogy

You've probably done automation already in Python:

```python
# Manual: you open each file and rename it yourself 😩
# Automated: a script does it for you 😎

import os
for i, filename in enumerate(os.listdir("photos")):
    os.rename(f"photos/{filename}", f"photos/holiday_{i}.jpg")
```

A Python script = a workflow written in code.
An **n8n workflow** = the same idea, built with **drag-and-drop nodes** instead of code.

### Common automation examples

| Trigger (when…) | Action (do…) |
|-----------------|--------------|
| A new form is submitted | Save it to Google Sheets + send a thank-you email |
| Every Monday at 9 AM | Send the team a weekly report |
| A new email arrives with "invoice" | Save the attachment to Google Drive |
| A new order is placed | Notify the shop owner on Slack/WhatsApp |

> Remember from Day 1: every workflow starts with a **trigger** and then runs **actions** (nodes).

---

## Part 2: Traditional automation vs AI-powered automation

### Traditional automation: follows fixed rules 📏

It does **exactly** what you tell it, using **if/else rules**. It works great when the input is **always in the same format**.

```python
# Traditional automation: strict rules
def save_task(form):
    task     = form["task_name"]    # must be filled in this exact box
    deadline = form["deadline"]     # must be a date like 2026-12-20
    priority = form["priority"]     # must be "High", "Medium" or "Low"
    sheet.add_row(task, deadline, priority)
```

✅ Fast, cheap, predictable
❌ Breaks if the input is messy or written differently

### AI-powered automation: understands meaning 🧠

It can handle **normal human language**, even when people write things in different ways.

All of these mean the same thing to an AI:
```
"Submit the report by Friday, it's urgent"
"Urgent!! report submission this friday"
"I need to finish my report before Friday, high priority please"
```

Traditional automation would get **confused** by these. AI understands all of them and extracts:

| Task | Deadline | Priority |
|------|----------|----------|
| Submit report | Friday | High |

### Side-by-side comparison

| | Traditional automation | AI-powered automation |
|-|------------------------|-----------------------|
| **Works with** | Fixed formats (forms, exact values) | Normal language (chat, emails, notes) |
| **How it decides** | if/else rules you write | Understands meaning |
| **Handles messy input?** | ❌ No | ✅ Yes |
| **Speed & cost** | Very fast, almost free | A bit slower, uses an LLM (costs tokens) |
| **Predictability** | 100% the same every time | Usually right, but can make mistakes |
| **Best for** | Simple, repeated, well-structured tasks | Tasks that need understanding |

### Analogy: vending machine vs a shopkeeper 🏪

- **Vending machine** (traditional): press **B4** → get chips. Press the wrong button → wrong item. It can't understand "something salty but not too spicy".
- **Shopkeeper** (AI-powered): you say *"something salty but not too spicy"* and they **understand** and hand you the right packet.

> 💡 **In real projects we often use both together:** AI to **understand** the messy input, and normal automation to **do the steps** reliably.

---

## Part 3: Understanding APIs with simple examples

### What is an API?

**API** = **A**pplication **P**rogramming **I**nterface.

Simple meaning: **an API is a way for one program to talk to another program.**

### Analogy: a waiter in a restaurant 🍽️

```
   You (customer)  ──order──▶  Waiter  ──▶  Kitchen
        ◀──────────── food ────────────────────┘
```

- **You** = your program (or n8n)
- **Kitchen** = another app's system (Google, weather service…)
- **Waiter** = the **API**: takes your request to the kitchen and brings back the result

You don't need to know **how** the kitchen cooks. You just order from the **menu** (the API documentation).

### Real examples you already use

| When you… | An API is used to… |
|-----------|--------------------|
| Check the weather on your phone | Get weather data from a weather service |
| "Login with Google" on a website | Check your identity with Google |
| Pay with UPI on a shopping site | Talk to the bank/payment system |
| Our Day 2 agent searched the web | Talk to SerpApi |
| Our agent used Gemini | Talk to Google's Gemini API |

### API request and response

Every API conversation has two parts:

1. **Request** → what you ask for
2. **Response** → what you get back (usually in **JSON**)

**Example: asking a weather API**

Request:
```
GET https://api.weather-example.com/current?city=Mumbai
```

Response (JSON):
```json
{
  "city": "Mumbai",
  "temperature": 31,
  "condition": "Sunny"
}
```

### Python analogy

JSON looks exactly like a **Python dictionary**! 🎉

```python
import requests

response = requests.get("https://api.weather-example.com/current",
                        params={"city": "Mumbai"})
data = response.json()      # becomes a Python dictionary

print(data["temperature"])  # 31
```

### Common request types (just the basics)

| Type | Meaning | Real-life example |
|------|---------|-------------------|
| **GET** | Read / fetch data | "Show me my tasks" |
| **POST** | Send / create new data | "Add a new task" |
| **PUT / PATCH** | Update existing data | "Mark task as done" |
| **DELETE** | Remove data | "Delete this task" |

### API keys and permissions (reminder)

Most APIs need you to **prove who you are**:
- **API key** = a secret password (like our Gemini and SerpApi keys)
- **OAuth / "Sign in with Google"** = you log in and click **Allow** to give permission (we use this for Google Sheets today)

> 💡 **Good news:** in n8n you rarely write API requests yourself. Each app node (Google Sheets, Gmail, Slack…) **already knows how to talk to that app's API**. You just fill in the boxes!

---

## Part 4: Connecting external applications with n8n

### n8n nodes = ready-made API connectors 🔌

n8n has **hundreds of nodes** for popular apps. Each node handles the API work for you.

```
Without n8n:  write Python code + read API docs + handle login + handle errors 😓
With n8n:     drag the "Google Sheets" node → log in → choose the action 😎
```

| App | What you can do |
|-----|-----------------|
| **Google Sheets** | Add rows, read rows, update rows |
| **Gmail** | Send and read emails |
| **Google Calendar** | Create and read events |
| **Slack / Telegram** | Send messages |
| **HTTP Request** | Talk to **any** API, even without a ready-made node |

### Two ways to use an app in n8n

| | **App as a normal node** | **App as an agent tool** |
|-|-------------------------|--------------------------|
| **Who decides when it runs?** | The workflow (always runs at that step) | The **AI agent** decides |
| **Example** | Every form submission → add a row | User says "add a task" → agent chooses to add a row |
| **Like in Python** | A function you always call | A function the AI *may* call when needed |

Today we use **Google Sheets as an agent tool**, so the agent decides when to save and when to read.

### Credentials: connecting your account once

To use an app, n8n needs **permission** to access your account. You set this up once as a **credential**:
1. Create a credential for the app (for Google Sheets: **Google Sheets OAuth2**)
2. Sign in with your Google account
3. Click **Allow**
4. Reuse it in any workflow ✅

---

## Part 5: Introduction to Google Sheets integration

### Why Google Sheets?

- ✅ Free, and everyone has a Google account
- ✅ Easy to **see** your data (rows and columns)
- ✅ Works like a **simple database** for small projects

### Google Sheets as a simple database 🗄️

| Database word | Google Sheets word |
|---------------|--------------------|
| Table | Sheet |
| Column / field | Column |
| Record | Row |

### Python analogy: a sheet is a list of dictionaries

This sheet…

| Task | Deadline | Priority | Status |
|------|----------|----------|--------|
| Submit report | 2026-12-18 | High | Pending |
| Buy groceries | 2026-12-15 | Low | Done |

…is just like this Python list:

```python
tasks = [
    {"Task": "Submit report", "Deadline": "2026-12-18", "Priority": "High", "Status": "Pending"},
    {"Task": "Buy groceries", "Deadline": "2026-12-15", "Priority": "Low",  "Status": "Done"},
]
```

The **first row (headers)** = the dictionary **keys**. Every other row = one **dictionary**.

### Main Google Sheets actions in n8n

| Action | What it does | Python equivalent |
|--------|-------------|-------------------|
| **Append row** | Add a new row at the bottom | `tasks.append({...})` |
| **Get row(s)** | Read rows (all or filtered) | `[t for t in tasks if t["Status"] == "Pending"]` |
| **Update row** | Change an existing row | `tasks[0]["Status"] = "Done"` |
| **Delete row** | Remove a row | `tasks.pop(0)` |

### Prepare your sheet

Create a new Google Sheet named **Task Manager** with these headers in **row 1**:

| Task | Deadline | Priority | Status |
|------|----------|----------|--------|

⚠️ Header names matter! The agent uses them to know which column is which.

---

## Part 6: Extracting useful information from natural language

### What is "natural language"?

**Natural language** = the normal way humans speak and write.
> *"Hey, remind me to call the bank tomorrow morning, it's kind of important."*

Computers (and Google Sheets) need **structured data**, with clear fields:

| Task | Deadline | Priority |
|------|----------|----------|
| Call the bank | 2026-12-12 | Medium |

**Extraction** = turning messy sentences into clean, structured data. LLMs are **excellent** at this!

### Unstructured vs structured data

| Unstructured (messy) | Structured (clean) |
|----------------------|--------------------|
| Free text, chats, emails | Tables, JSON, fixed fields |
| "Finish slides by Monday, urgent" | `{"task": "Finish slides", "deadline": "Monday", "priority": "High"}` |
| Easy for humans | Easy for computers |

### Python analogy: why normal code struggles

Try doing it with normal Python:

```python
message = "Finish the slides by Monday, it's urgent"

# Rule-based attempt 😓
if "urgent" in message:
    priority = "High"
# ...but what about "ASAP", "very important", "top priority", "jaldi karna hai"?
# and how do we find the task name and date? Too many rules!
```

With an LLM, you just **ask**:

```
Extract the task, deadline and priority from this message.
Return JSON with keys: task, deadline, priority.

Message: "Finish the slides by Monday, it's urgent"
```

LLM answer:
```json
{"task": "Finish the slides", "deadline": "Monday", "priority": "High"}
```

### Examples of extraction

| User message | Task | Deadline | Priority |
|--------------|------|----------|----------|
| "Pay electricity bill by 20th, very important" | Pay electricity bill | 20th | High |
| "Maybe clean my room this weekend" | Clean room | This weekend | Low |
| "Prepare for the Python quiz tomorrow" | Prepare for Python quiz | Tomorrow | Medium (not mentioned → default) |

### Tricky part 1: dates like "tomorrow" 📅

"Tomorrow" means nothing unless you know **today's date**. Remember from Day 1: **LLMs don't have a clock!**

✅ **Fix:** tell the agent today's date in the **system prompt**:
```
Today's date is {{ $now }}.
Always save deadlines in the format YYYY-MM-DD.
```
Now "tomorrow" becomes a real date like `2026-12-12`.

### Tricky part 2: missing information 🤔

What if the user says *"Add a task: buy milk"* (no deadline, no priority)?

You decide the rule in the system prompt:
- **Option A:** use defaults → priority = "Medium", deadline = "Not set"
- **Option B:** ask the user → *"Sure! When is it due?"*

### How the agent fills the sheet columns automatically

In n8n, when Google Sheets is used as a **tool**, you can let the **AI fill each column** from the user's message. (Look for the ✨ **"Let the model define this parameter"** button next to a field.)

```
User says:  "Submit report by Friday, high priority"
                   │
                   ▼  (AI extracts)
Task     → "Submit report"
Deadline → "2026-12-18"
Priority → "High"
Status   → "Pending"
                   │
                   ▼
   New row added to Google Sheets ✅
```

---

## Part 7: Reading and writing data using AI agents

### Writing data (saving) ✍️

```
User: "Add a task: book train tickets by Sunday, high priority"
   │
   ▼
🧠 Agent THINKS: "The user wants to save a task → use the Save Task tool"
   │
   ▼
🛠️ Agent ACTS: Save Task (Google Sheets: Append row)
              Task=Book train tickets, Deadline=2026-12-13, Priority=High, Status=Pending
   │
   ▼
💬 Agent replies: "Done! I've added 'Book train tickets' (due 13 Dec, High priority)."
```

### Reading data (retrieving) 📖

```
User: "What are my pending tasks?"
   │
   ▼
🧠 Agent THINKS: "The user wants to see tasks → use the Get Tasks tool"
   │
   ▼
🛠️ Agent ACTS: Get Tasks (Google Sheets: Get rows)
   │
   ▼
👀 Agent OBSERVES: all rows from the sheet
   │
   ▼
🧠 Agent filters to Status = "Pending" and writes a friendly list
   │
   ▼
💬 "You have 2 pending tasks:
    1. Submit report (due 18 Dec, High)
    2. Book train tickets (due 13 Dec, High)"
```

### Python analogy: the agent's two tools

```python
def save_task(task, deadline, priority):
    """Save a new task to the task list."""
    sheet.append_row([task, deadline, priority, "Pending"])

def get_tasks():
    """Get all saved tasks from the task list."""
    return sheet.get_all_rows()
```

The agent reads these **descriptions** (just like on Day 1 and Day 2) and decides which one to call.

### The agent is smart with the results

Once the agent has the rows, it can answer many different questions **without new tools**:

| User asks | What the agent does |
|-----------|---------------------|
| "Show all my tasks" | Lists every row |
| "What's pending?" | Filters Status = Pending |
| "Which tasks are high priority?" | Filters Priority = High |
| "What's due this week?" | Compares deadlines with today's date |
| "What should I do first?" | Sorts by deadline and priority, then suggests |

---

## Part 8: Our project architecture

### Hands-on project: AI Task Management Assistant 📋

An AI agent that can:
- ✅ Understand task requests in normal language
- ✅ Extract the **task name, deadline and priority**
- ✅ **Save** tasks to Google Sheets automatically
- ✅ **Retrieve** saved tasks
- ✅ Show **pending tasks** when asked

```
[ When chat message received ]  ──▶  [ AI Agent ]
                                          │
          ┌──────────────┬────────────────┼──────────────────┐
          ▼              ▼                ▼                  ▼
   [ Gemini Chat   [ Simple       [ Save Task          [ Get Tasks
     Model ]         Memory ]       (Google Sheets:      (Google Sheets:
                                    Append row) ]        Get rows) ]
      🧠 brain       📒 memory       ✍️ write             📖 read
```

### Compare with earlier days

| | Day 1 | Day 2 | Day 3 |
|-|-------|-------|-------|
| Brain (LLM) | ✅ | ✅ | ✅ |
| Memory | ❌ | ✅ | ✅ |
| Tools | Time, Calculator | Wikipedia, Web Search | **Google Sheets (save + read)** |
| Works inside a real app | ❌ | ❌ | ✅ |
| Saves data permanently | ❌ | ❌ | ✅ |

### Build steps (summary)

1. **Create the Google Sheet** "Task Manager" with headers: `Task | Deadline | Priority | Status`.
2. **Start the workflow:** Chat Trigger → AI Agent → Gemini Chat Model → Simple Memory.
3. **Set up the Google Sheets credential** (Google Sheets OAuth2 → sign in → Allow).
4. **Add tool 1: Save Task**
   - Google Sheets tool → action **Append row**
   - Choose your sheet
   - Let the model fill **Task, Deadline, Priority**; set **Status** = `Pending`
   - Description: *"Use this to save a new task to the task list."*
5. **Add tool 2: Get Tasks**
   - Google Sheets tool → action **Get row(s)**
   - Choose the same sheet
   - Description: *"Use this to read all saved tasks from the task list."*
6. **Write the system prompt** (below).
7. Click **Open chat** and test!

### System prompt for this project

```
You are a friendly Task Management Assistant.

Today's date is {{ $now }}.

Your job:
- When the user wants to add a task, extract:
  - Task name (short and clear)
  - Deadline (convert words like "tomorrow" or "next Monday" into YYYY-MM-DD)
  - Priority (High, Medium or Low)
- Save the task using the Save Task tool.
- When the user asks about their tasks, use the Get Tasks tool.

Rules:
- If priority is not mentioned, use "Medium".
- If the deadline is not mentioned, ask the user for it.
- After saving, confirm the task details back to the user.
- When showing tasks, use a short numbered list.
- Never make up tasks that are not in the sheet.
```

### Test questions to try

| # | Test message | What it checks |
|---|--------------|----------------|
| 1 | "Add a task: submit project report by Friday, high priority" | Extraction + saving |
| 2 | "I need to buy groceries tomorrow" | Date conversion + default priority |
| 3 | "Add a task to call the bank" | Missing deadline → agent should ask |
| 4 | "Show me all my tasks" | Reading data |
| 5 | "What are my pending tasks?" | Reading + filtering |
| 6 | "Which of my tasks are urgent?" | Understanding "urgent" = High priority |
| 7 | "What should I do first?" | Reasoning over the data |

> 🔍 **Tip:** after each message, open your **Google Sheet** and watch new rows appear. Also check the **agent logs** to see which tool was called and what values the AI filled in.

---

## Part 9: Common problems and fixes 🛠️

| Problem | Likely cause | Fix |
|---------|-------------|-----|
| Google Sheets credential error | Login/permission not completed | Reconnect the credential and click **Allow** |
| Row added but columns are empty | Header names don't match | Make sure row 1 has exactly `Task, Deadline, Priority, Status` |
| Wrong dates (e.g. last year) | Agent doesn't know today's date | Add `Today's date is {{ $now }}` to the system prompt |
| Dates in random formats | No format rule | Add "Save deadlines in YYYY-MM-DD format" |
| Agent says it saved, but no new row | The tool wasn't actually called | Check the logs; improve the tool description |
| Agent shows tasks that don't exist | Hallucination | Add "Never make up tasks that are not in the sheet" |
| Same task saved twice | User repeated the message | Add "Check if the task already exists before saving" |

> 🏆 **Golden rule (from Day 2):** don't guess, **check the logs!**

---

## Recap: today in 10 lines

1. **Workflow automation** = the computer does a series of steps for you.
2. **Traditional automation** follows fixed rules. **AI automation** understands messy human language.
3. Real projects often use **both**: AI to understand, automation to act.
4. An **API** is how programs talk to each other, like a **waiter** between you and the kitchen.
5. APIs use **requests** (GET, POST…) and return **responses** in **JSON** (like Python dictionaries).
6. n8n nodes are **ready-made API connectors**. Connect your account once using **credentials**.
7. **Google Sheets** works like a simple database: a sheet is a **list of dictionaries**.
8. **Extraction** = turning natural language into **structured data** (task, deadline, priority).
9. Give the agent **today's date** so it can understand "tomorrow" and "next Friday".
10. The agent **writes** (Append row) and **reads** (Get rows) data, deciding by itself which to use. 🎉

---

## Quick quiz

1. What is the main difference between traditional and AI-powered automation?
   *Answer: traditional automation follows fixed rules and needs clean input. AI-powered automation can understand messy natural language.*

2. In the restaurant analogy, what is the API?
   *Answer: the waiter, who carries requests to the kitchen and brings back the response.*

3. What format do most APIs return data in, and what is it similar to in Python?
   *Answer: JSON, which looks like a Python dictionary.*

4. A Google Sheet with headers and rows is similar to which Python data structure?
   *Answer: a list of dictionaries.*

5. What does "extracting information from natural language" mean?
   *Answer: turning a normal sentence into structured fields, such as task, deadline and priority.*

6. Why must we put today's date in the system prompt?
   *Answer: LLMs don't know the current date, so they can't convert "tomorrow" or "next Friday" into real dates without it.*

7. What is the difference between using Google Sheets as a normal node and as an agent tool?
   *Answer: a normal node always runs at that step. As a tool, the AI agent decides when to use it.*

---

## Key terms (glossary)

| Term | Simple meaning |
|------|----------------|
| **Workflow automation** | Making a computer do a series of steps automatically |
| **Traditional automation** | Automation that follows fixed if/else rules |
| **AI-powered automation** | Automation that uses an LLM to understand meaning |
| **API** | A way for one program to talk to another |
| **Request / Response** | What you ask an API for / what it sends back |
| **JSON** | A data format that looks like a Python dictionary |
| **GET / POST** | Read data / send new data |
| **OAuth** | Giving an app permission by signing in and clicking "Allow" |
| **Credential** | Saved login/permission for an app in n8n |
| **Google Sheets** | Google's free online spreadsheet, used as a simple database |
| **Append row** | Add a new row at the bottom of a sheet |
| **Get rows** | Read rows from a sheet |
| **Natural language** | Normal human speech or writing |
| **Structured data** | Data in clear fields, such as a table or JSON |
| **Extraction** | Pulling structured fields out of natural language |

---

## Coming up on Day 4 👀

You now know all the building blocks: **LLM 🧠 + system prompt 📋 + memory 📒 + tools 🛠️ + web search 🌐 + apps 📊**.

Tomorrow you put everything together to build a complete project from start to finish:
**MLOps Interview Preparation Assistant** 🎓, an agent that creates study roadmaps, asks interview questions, explains concepts simply, searches for resources and remembers your conversation.

See you tomorrow! 🚀
