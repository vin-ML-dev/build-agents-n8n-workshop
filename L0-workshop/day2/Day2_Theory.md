# Day 2: Building AI Agents with Memory and Web Search

**Agentic AI Bootcamp: From Zero to AI Agent Builder**
Day 2 of 4 | You only need basic Python. No AI/ML knowledge needed.

---

## Quick recap of Day 1

- **LLM** = a brain that predicts the next word. It can **talk** but can't **do**.
- **AI Agent** = LLM + instructions + **tools**, working in a **Think → Act → Observe** loop.
- **Tool calling** = the LLM decides which tool (function) to use, and n8n runs it.
- We built an agent with **get_time** and **Calculator** tools.

### But our Day 1 agent had two big problems 😕

**Problem 1: it forgets everything.**
```
You:   My name is John.
Agent: Nice to meet you, John!
You:   What is my name?
Agent: I'm sorry, I don't know your name.   ❌
```

**Problem 2: it doesn't know anything recent.**
```
You:   What is the latest news in AI this week?
Agent: I don't have access to current information.   ❌
```

> 🎯 **Today we fix both problems** by giving our agent **Memory** 📒 and **Web Search** 🌐.

---

## What we will learn today

1. What a **system prompt** is and how to write a good one
2. What **memory** is in AI agents, and why LLMs forget
3. What **conversational context** means
4. Why LLMs need **external tools**
5. How agents **select and use** tools
6. Adding **Simple Memory** in n8n
7. Connecting **multiple tools** in n8n
8. Using **Wikipedia** and **Web Search (SerpApi)** to get up-to-date information
9. **Testing and debugging** AI agents
10. Building the **Smart AI Research Assistant** 🎉

---

## Part 1: Understanding system prompts

### Two kinds of prompts

| | **User prompt** | **System prompt** |
|-|----------------|-------------------|
| **Who writes it?** | The user, in the chat | The developer (you!) |
| **When?** | Every message | Once, when building the agent |
| **What does it do?** | Asks a question | Sets the agent's **role, rules and behaviour** |
| **Can the user see it?** | Yes | No, it works in the background |
| **Example** | "What is Python?" | "You are a friendly teacher. Keep answers short." |

### Simple analogy: a new employee 👔

- **System prompt** = the **job description and company rules** given on day one.
  *"You work at the help desk. Always be polite. Never share passwords. Answer only about our products."*
- **User prompt** = each **customer question** that comes in during the day.

The employee follows the job description for **every** customer. That's exactly what a system prompt does.

### Python analogy

Think of the system prompt as **default settings** that apply to every call:

```python
def agent(user_message,
          system_prompt="You are a helpful teacher. Answer in simple words."):
    return llm(system_prompt + "\n" + user_message)

agent("What is a loop?")        # follows the system prompt
agent("What is a function?")    # follows the system prompt again
```

You set it **once**, and it affects **every** answer.

### What goes into a good system prompt?

| Part | Question it answers | Example |
|------|---------------------|---------|
| **Role** | Who is the agent? | "You are a research assistant." |
| **Goal** | What is its main job? | "Help students find accurate information." |
| **Tool rules** | When should it use each tool? | "Use Web Search for recent news." |
| **Style** | How should it answer? | "Use simple words and bullet points." |
| **Limits** | What should it NOT do? | "If you are not sure, say you don't know." |

### Example: the system prompt for today's project

```
You are a Smart Research Assistant for students.

Your job:
- Answer questions clearly and in simple language.
- Remember what the user told you earlier in the conversation.

Tool rules:
- Use the Wikipedia tool for general knowledge (people, places, history, concepts).
- Use the Web Search tool for recent or current information (news, prices, latest updates).
- If you can answer from your own knowledge, you don't need a tool.

Style:
- Keep answers short (under 150 words) unless the user asks for more.
- If you used a tool, mention where the information came from.
- If you are not sure about something, say so. Never make up facts.
```

### Try it yourself ✍️

Change only the system prompt and ask the same question each time: **"What is gravity?"**
1. "You are a physics professor."
2. "You are explaining to a 5-year-old."
3. "Answer only in 1 sentence."

👉 You will see the **same question get completely different answers**, which shows how powerful the system prompt is.

---

## Part 2: What is memory in AI agents?

### Surprise fact: LLMs have no memory! 🤯

Every time you send a message to an LLM, it starts **completely fresh**. It does not remember your last message.

### Python analogy: a function with no saved state

```python
def llm(message):
    # This function has no memory.
    # Every call is brand new; nothing is saved between calls.
    return reply

llm("My name is John")    # "Nice to meet you, John!"
llm("What is my name?")    # "I don't know."   ❌
```

Just like a normal Python function, it **forgets local variables** after it returns.

### So how does ChatGPT "remember"? The trick! 🎩

The app **sends the whole conversation again** with every new message.

```python
chat_history = []   # 📒 this list IS the memory

def chat(user_message):
    chat_history.append("User: " + user_message)

    # Send ALL previous messages + the new one to the LLM
    reply = llm("\n".join(chat_history))

    chat_history.append("AI: " + reply)
    return reply

chat("My name is John")   # "Nice to meet you, John!"
chat("What is my name?")   # "Your name is John!"   ✅
```

What the LLM actually receives on the second message:
```
User: My name is John
AI: Nice to meet you, John!
User: What is my name?
```

Now it can "see" the name, so it answers correctly.

> 💡 **Key idea:** **Memory = saving past messages in a list and sending them back to the LLM every time.**
> The LLM didn't really remember. We **reminded** it!

### Real-life analogy: a doctor's patient file 🩺

A doctor sees hundreds of patients and can't remember everyone. So before each visit, they **read your file** (past visits, medicines, allergies). Then they can talk to you as if they remember you.

- **Patient file** = chat history (memory)
- **Doctor reading the file** = the LLM reading past messages
- **Doctor** = the LLM

---

## Part 3: Understanding conversational context

### What is context?

**Context** = all the information the LLM can "see" **right now** when answering.

It usually includes:
1. The **system prompt** 📋
2. The **chat history** (memory) 📒
3. The **current user message** 💬
4. Any **tool results** 🛠️

### Why context matters: follow-up questions

Humans talk using words like **"it", "that", "he", "more"**. These only make sense with context.

```
You:   Who invented the telephone?
Agent: Alexander Graham Bell.
You:   When was HE born?             ← "he" = Bell (needs context!)
Agent: He was born in 1847.
You:   Tell me MORE about that.     ← "that" = Bell's life (needs context!)
```

Without memory, the agent would ask: *"Who is 'he'?"* ❌

### The limit: context window 📏

An LLM can only read a **limited amount of text** at a time. This is called its **context window** (measured in **tokens**, as we learned on Day 1).

If the conversation gets very long:
- It may not fit in the context window
- It costs more (more tokens sent every time)
- It gets slower

### Solution: only remember the last few messages

Most agents keep only the **most recent N messages**, like a sliding window.

```python
chat_history = chat_history[-10:]   # keep only the last 10 messages
```

```
Message 1   ❌ forgotten
Message 2   ❌ forgotten
Message 3   ✅ ┐
Message 4   ✅ │
Message 5   ✅ ├─ last 5 messages remembered
Message 6   ✅ │
Message 7   ✅ ┘  ← newest
```

This is **exactly** what n8n's **Simple Memory** does. You choose the number with the **Context Window Length** setting.

### Session ID: whose memory is it? 👥

If many people use the same agent, we don't want John's chat mixed with Rahul's!

Each chat gets a **session ID**, like a separate notebook for each person:

```python
memory = {
    "session_john": ["My name is John", "..."],
    "session_rahul": ["I like cricket", "..."],
}
```

n8n's Chat Trigger handles session IDs **automatically**, so each chat window gets its own memory.

### Types of memory (just for awareness)

| Type | Simple meaning | Used in this bootcamp? |
|------|----------------|------------------------|
| **Short-term memory** | Remembers the current conversation | ✅ Yes (Simple Memory) |
| **Long-term memory** | Remembers you across days/weeks (stored in a database) | ❌ Not covered |

---

## Part 4: Why do LLMs need external tools?

On Day 1 we saw LLMs are weak at time and maths. Here is the **full picture**:

| What the LLM can't do well | Why | Tool that fixes it |
|----------------------------|-----|--------------------|
| Know the current time | No clock | `get_time` (Day 1) |
| Do exact maths | It predicts, it doesn't calculate | Calculator (Day 1) |
| Know recent events | Training stopped at a certain date (**knowledge cutoff**) | **Web Search** (today) |
| Give reliable facts on every topic | It may **hallucinate** | **Wikipedia** (today) |
| Read/write your files and apps | No access | Google Sheets (Day 3) |

### Analogy: a brilliant student in an exam hall 🎓

Imagine the smartest student in college, but they've been **locked in a room since last year** with **no phone, no internet, no calculator**.
- They can explain concepts brilliantly ✅
- But ask them "Who won yesterday's match?" and they **can't know** ❌

**Tools** = handing that student a phone with Google, Wikipedia and a calculator. 📱

### Knowledge cutoff (important term)

Every LLM learned from data up to a certain date. This is its **knowledge cutoff**.
Anything that happened **after** that date is unknown to it, unless it **searches the web**.

---

## Part 5: How do agents select and use tools?

### The agent reads a "menu" of tools 📜

When the agent starts, n8n gives the LLM a **list of available tools**, each with a **name** and **description**:

```
Available tools:
1. wikipedia   → "Look up general knowledge about people, places, history and concepts."
2. web_search  → "Search the internet for recent news and up-to-date information."
3. calculator  → "Do exact maths calculations."
```

The LLM reads the user's question and **matches it to the best tool**, like choosing from a restaurant menu.

### Step-by-step example

**User:** *"Who is the current CEO of Google and when was Google founded?"*

```
🧠 THINK:   "Current CEO" → this might have changed → I need Web Search.
            "When founded" → general history → Wikipedia is good.

🛠️ ACT 1:    web_search("current CEO of Google")
👀 OBSERVE: (search results about the CEO)

🛠️ ACT 2:    wikipedia("Google")
👀 OBSERVE: "Google was founded in September 1998..."

🧠 THINK:   I have everything I need.
💬 ANSWER:  "The current CEO of Google is ...  Google was founded in 1998."
```

> The agent can call **more than one tool**, and can call tools **one after another**, until it has enough information.

### Python analogy: the agent as a smart `if/elif`

```python
def choose_tool(question):
    if "latest" in question or "today" in question or "current" in question:
        return web_search(question)
    elif "who was" in question or "history" in question:
        return wikipedia(question)
    elif any(op in question for op in "+-*/"):
        return calculator(question)
    else:
        return "answer from own knowledge"
```

⚠️ **But the real agent is much smarter than this!** It doesn't look for keywords. It **understands the meaning** of the question. The `if/elif` is just a way to picture the decision.

### What helps the agent pick the right tool?

| ✅ Do this | ❌ Avoid this |
|-----------|--------------|
| Clear tool names: `web_search` | Vague names: `tool1` |
| Clear descriptions: "Search for recent news" | Vague descriptions: "Gets data" |
| Tool rules in the system prompt | No guidance at all |
| Tools that do different jobs | Two tools that do the same thing |

---

## Part 6: Web search and up-to-date information

### Wikipedia tool 📚

- Searches **Wikipedia** and returns a summary.
- Best for: **general knowledge** (people, places, history, science concepts).
- ✅ Free, no API key needed
- ❌ Not good for breaking news or very recent events

### Web Search tool (SerpApi) 🌐

- **SerpApi** is a service that lets programs get **Google search results**.
- Best for: **recent and current information** (news, prices, latest versions, today's events).
- Needs a **free SerpApi account + API key**.
- ⚠️ The free plan has a **limited number of searches per month**, so don't waste them!

### Which tool for which question?

| Question | Best tool |
|----------|-----------|
| "Who was Mahatma Gandhi?" | 📚 Wikipedia |
| "What is photosynthesis?" | 📚 Wikipedia (or the LLM's own knowledge) |
| "What is today's weather in Mumbai?" | 🌐 Web Search |
| "Latest news about AI this week?" | 🌐 Web Search |
| "What is 15% of 3,200?" | 🧮 Calculator |
| "Write a poem about rain" | 🧠 No tool, just the LLM |

### How retrieving up-to-date information works

```
User asks about something recent
          │
          ▼
Agent thinks: "This is recent → I don't know it → use Web Search"
          │
          ▼
SerpApi searches Google → returns top results (titles + short snippets)
          │
          ▼
LLM READS the results and writes a clear, simple answer
          │
          ▼
User gets a fresh, up-to-date answer ✅
```

> 💡 **Important:** the search tool only **finds** information. The **LLM** still has to **read and summarise** it. That's the teamwork between brain and tools!

---

## Part 7: Our project architecture

### Hands-on project: Smart AI Research Assistant 🔬

An AI agent that:
- **Remembers** the conversation (Simple Memory)
- Looks up **general knowledge** (Wikipedia)
- Searches the internet for **fresh information** (SerpApi)

```
[ When chat message received ]  ──▶  [ AI Agent ]
                                          │
          ┌──────────────┬────────────────┼────────────────┐
          ▼              ▼                ▼                ▼
   [ Gemini Chat   [ Simple       [ Wikipedia      [ SerpApi
     Model ]         Memory ]       tool ]           (Web Search) ]
      🧠 brain       📒 memory      📚 knowledge     🌐 internet
```

### Compare with Day 1

| | Day 1 Agent | Day 2 Agent |
|-|------------|-------------|
| Brain (LLM) | ✅ Gemini | ✅ Gemini |
| System prompt | Basic | **Detailed, with tool rules** |
| Memory | ❌ | ✅ Simple Memory |
| Tools | get_time, Calculator | **Wikipedia, Web Search** |
| Knows recent info | ❌ | ✅ |
| Remembers you | ❌ | ✅ |

### Build steps (summary)

1. **Start** from the Day 1 workflow (or a new one): Chat Trigger → AI Agent → Gemini Chat Model.
2. **Add memory:** click the **Memory** slot under the AI Agent → choose **Simple Memory** → set **Context Window Length** (e.g. 10).
3. **Add tool 1:** **Wikipedia** tool (no setup needed).
4. **Add tool 2:** **SerpApi** tool → create a credential with your SerpApi API key.
5. **Write the system prompt** in the AI Agent options (use the example from Part 1).
6. Click **Open chat** and test!

### Test questions to try

| # | Test question | What it checks |
|---|---------------|----------------|
| 1 | "Hi, my name is John and I love space." | Memory (saving) |
| 2 | "What is my name and what do I love?" | Memory (recalling) ✅ |
| 3 | "Who was Kalpana Chawla?" | 📚 Wikipedia |
| 4 | "When was she born?" | Context ("she") + memory |
| 5 | "What is the latest news about ISRO?" | 🌐 Web Search |
| 6 | "Summarise everything we discussed so far." | Memory across the whole chat |

> 🔍 **Tip:** after each question, open the **agent logs** and check:
> - which tool was picked (or none)
> - what input the agent sent to the tool
> - what the tool returned
>
> **Experiment:** remove Simple Memory and ask question 2 again. The agent will forget your name! Add memory back and it works again.

---

## Part 8: Testing and debugging AI agents

AI agents don't always behave perfectly. Testing = **checking that the agent does what we expect**.

### How to test an agent

1. **Make a list of test questions** that cover every feature (memory, each tool, no-tool questions).
2. **Run each question** and check the answer.
3. **Check the logs:** was the right tool used?
4. **Fix** the problem (usually the system prompt or a tool description).
5. **Test again.** Repeat until it works well.

### Python analogy

It's like testing a function with different inputs:

```python
assert agent("What is my name?") == "John"          # memory test
assert "wikipedia" in tools_used("Who was Newton?")  # tool test
```

(We don't write these in n8n; we test by chatting. But the idea is the same.)

### Common problems and fixes 🛠️

| Problem | Likely cause | Fix |
|---------|-------------|-----|
| Agent forgets my name | No memory attached, or window too small | Add Simple Memory; increase Context Window Length |
| Agent never uses Web Search | Vague tool description or no tool rule | Add "Use Web Search for recent information" to the system prompt |
| Agent uses the wrong tool | Tool descriptions overlap | Make each description clearly different |
| Error: credentials / 401 / unauthorized | Wrong or missing API key | Re-check the key in the credential |
| Error: 429 / rate limit / quota | Too many requests on a free plan | Wait a bit, or use your own API key |
| Agent makes up facts | No rule against guessing | Add "If unsure, say you don't know" |
| Answers are too long | No style rule | Add "Keep answers under 100 words" |

### Golden debugging rule 🏆

> **Don't guess. Check the logs!**
> The logs show exactly what the agent thought, which tool it called and what it got back. 90% of problems become obvious there.

---

## Recap: today in 10 lines

1. A **system prompt** is the agent's job description: role, rules, tool usage, style.
2. **LLMs have no memory** on their own. Every message starts fresh.
3. **Memory** = saving past messages and **sending them back** to the LLM each time.
4. **Context** = everything the LLM can see right now (system prompt + history + message + tool results).
5. The **context window** is limited, so **Simple Memory** keeps only the last N messages.
6. A **session ID** keeps each user's memory separate.
7. LLMs have a **knowledge cutoff**, so they need **tools** for fresh information.
8. Agents pick tools by reading their **names and descriptions**, plus the rules in the **system prompt**.
9. **Wikipedia** = general knowledge 📚, **Web Search (SerpApi)** = recent information 🌐.
10. **Test with a question list, debug with the logs.** 🔍

---

## Quick quiz

1. What is the difference between a system prompt and a user prompt?
   *Answer: the system prompt is written once by the developer and sets the agent's role and rules. The user prompt is each question the user types.*

2. Does an LLM remember previous messages by itself?
   *Answer: No. Memory works by sending the past messages back to the LLM with every new message.*

3. What does "Context Window Length" in Simple Memory control?
   *Answer: how many recent messages the agent remembers.*

4. Why do we need a session ID?
   *Answer: so each user/chat has its own separate memory.*

5. What is a knowledge cutoff?
   *Answer: the date after which the LLM has no information, because its training data stopped there.*

6. Which tool would you use for "Who was Isaac Newton?" and which for "What's the latest iPhone?"
   *Answer: Wikipedia for Newton; Web Search for the latest iPhone.*

7. Your agent keeps using the wrong tool. What two things should you check?
   *Answer: the tool descriptions and the tool rules in the system prompt (and check the logs!).*

---

## Key terms (glossary)

| Term | Simple meaning |
|------|----------------|
| **System prompt** | Hidden instructions that set the agent's role, rules and style |
| **User prompt** | The message the user types |
| **Memory** | Saved past messages that get sent back to the LLM |
| **Simple Memory** | n8n's memory node that keeps the last few messages |
| **Context** | Everything the LLM can see when answering |
| **Context window** | The maximum amount of text (tokens) an LLM can read at once |
| **Context Window Length** | In Simple Memory: how many past messages to keep |
| **Session ID** | A unique ID that keeps each user's chat memory separate |
| **Knowledge cutoff** | The date when the LLM's training data ends |
| **Wikipedia tool** | Looks up general knowledge on Wikipedia |
| **SerpApi** | A service that gives Google search results to programs |
| **Web Search tool** | Lets the agent search the internet for fresh information |
| **Hallucination** | When the AI confidently says something false |
| **Debugging** | Finding and fixing problems, mainly by checking logs |

---

## Coming up on Day 3 👀

Our agent can now **remember** and **search**, but it still can't **do work in other apps**.
Tomorrow we connect it to **Google Sheets** and build an **AI Task Manager** that:
- 📝 understands tasks typed in plain English ("Submit report by Friday, high priority")
- 💾 saves them to Google Sheets automatically
- 📋 shows your pending tasks when you ask

See you tomorrow! 🚀
