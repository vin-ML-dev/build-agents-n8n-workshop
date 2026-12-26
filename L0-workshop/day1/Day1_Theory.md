# Day 1: Introduction to LLMs and AI Agents

**Agentic AI Bootcamp: From Zero to AI Agent Builder**
Day 1 of 4 | You only need basic Python. No AI/ML knowledge needed.

---

## What we will learn today

By the end of today you will:

1. Know what a **Large Language Model (LLM)** is and how it works, in simple terms
2. Know the popular LLMs: **ChatGPT, Gemini and Claude**
3. Be able to write good **prompts**
4. Understand what an **AI Agent** is, and how it differs from an LLM and a chatbot
5. Know the **building blocks** of an AI agent
6. Understand **n8n**: nodes, triggers and workflows
7. Understand **tool calling**
8. Build your **first AI agent**, which can tell the time and do maths

> 💡 **Today's big idea in one line:**
> An **LLM** is a brain that can only *talk*. An **AI Agent** is that brain given *hands* (tools) so it can *do things*.

---

## Part 1: What is a Large Language Model (LLM)?

### Simple definition

An **LLM** is a computer program that has read a huge amount of text (books, websites, articles, code) and learned how to **understand and write human language**.

Let's break down the name:

| Word | Meaning |
|------|---------|
| **Large** | It is very big. It learned from a huge amount of text and has billions of internal "settings" (called *parameters*). |
| **Language** | It works with text: words, sentences, code. |
| **Model** | A program that learned patterns from data. |

### Think of it like a Python function

You already know functions in Python:

```python
def llm(prompt):
    # some very smart magic happens here
    return answer
```

That is really how we **use** an LLM:

- **Input** → some text (we call it a **prompt**)
- **Output** → some text (we call it a **response**)

```python
response = llm("What is the capital of France?")
print(response)   # "The capital of France is Paris."
```

You do **not** need to know what is inside the function to use it, just like you use `print()` or `len()` without knowing how they are written.

### What can an LLM do?

- Answer questions
- Explain concepts
- Write emails, essays, stories
- Write and explain code
- Summarise long text
- Translate between languages

---

## Part 2: How do LLMs work? (Simple intuition, no maths)

### The core idea: predict the next word

An LLM's main skill is surprisingly simple:

> **Given some text, it guesses the most likely next word.** Then it repeats.

**Try it: fill in the blank**

> "The sky is ______"

Most people say **"blue"**. Why? Because you have *seen* that phrase many times. You learned the pattern.

An LLM does the same thing, but it has read far more text than any human could.

### Step by step

```
Input:   "The capital of India is"
Guess:   "New"           → "The capital of India is New"
Guess:   "Delhi"         → "The capital of India is New Delhi"
Guess:   "."             → "The capital of India is New Delhi."
Stop.
```

The LLM writes **one piece at a time**, each time looking at everything written so far. That's why you see ChatGPT "typing" word by word!

### Python analogy: a smart autocomplete loop

```python
text = "The capital of India is"

while not finished:
    next_word = predict_next_word(text)   # the LLM's real job
    text = text + " " + next_word
```

Your phone keyboard's autocomplete does the same thing in a tiny way. An LLM is a **super-powered autocomplete**.

### Tokens (small but useful)

LLMs don't really read whole words. They read **tokens**, which are small chunks of text.

- `"playing"` might become `"play"` + `"ing"`
- Roughly, **1 token ≈ ¾ of an English word**

Why should you care? Because:
- LLM providers often **charge per token**
- Each LLM has a **limit** on how many tokens it can read at once (the *context window*)

### How does it learn? (One-line version)

1. **Training:** it reads huge amounts of text and keeps practising "guess the next word", correcting itself every time it's wrong.
2. **Fine-tuning:** humans then teach it to be helpful, polite and to follow instructions.

### Important limitations

| Limitation | What it means |
|------------|---------------|
| **No live knowledge** | It only knows what it learned during training. It doesn't know today's news by itself. |
| **No real clock** | It does **not** know the current date or time. |
| **Can be weak at exact maths** | It *predicts* answers, it doesn't *calculate*. Big calculations can come out wrong. |
| **Can "hallucinate"** | Sometimes it confidently says things that are false. |
| **Can't take actions** | By itself, it can only produce text. It can't send an email or open a file. |

> 🎯 **Remember this table!** The limitations "no clock" and "weak at maths" are exactly why we build our **get_time** and **calculator** tools today.

---

## Part 3: Introduction to ChatGPT, Gemini and Claude

These are three of the most popular AI assistants. Each one is built on top of an LLM.

| Assistant | Made by | Notes |
|-----------|---------|-------|
| **ChatGPT** | OpenAI | Made LLMs famous worldwide (launched late 2022) |
| **Gemini** | Google | Works well with Google products; has a free tier for developers (we will use it in this bootcamp) |
| **Claude** | Anthropic | Known for long documents, writing and coding |

### Key point

> **ChatGPT, Gemini and Claude are *apps* (chat websites).**
> Inside each app is an **LLM** (the brain).
> As developers, we can connect to these LLMs directly using an **API key**, without the chat website.

Analogy:
- **The LLM** = the engine 🛠️
- **ChatGPT / Gemini / Claude app** = the car built around the engine 🚗
- **In this bootcamp** we take the engine and put it into **our own** vehicle (our agent).

### What is an API key? (simple)

An **API key** is like a **password** that lets your program use someone else's service.

```python
# You don't need to run this; it's just to show the idea
api_key = "your-secret-key"
response = gemini.ask("Hello!", key=api_key)
```

⚠️ **Never share your API key publicly** (e.g. on GitHub or WhatsApp). Anyone with it can use your account.

---

## Part 4: Prompts and Prompt Engineering

### What is a prompt?

A **prompt** is the **input text** you give to an LLM.

```python
llm("Explain Python lists")   # ← this text is the prompt
```

### What is prompt engineering?

**Prompt engineering** = the skill of writing prompts **clearly** so the LLM gives **better answers**.

The LLM is like a very smart new intern. It knows a lot, but it doesn't know **what you want** unless you tell it clearly.

### Bad prompt vs good prompt

❌ **Bad:**
> Explain loops.

✅ **Good:**
> You are a friendly Python teacher. Explain `for` loops to a complete beginner in under 100 words. Use one simple example with a list of fruits.

The second one tells the LLM **who to be**, **who the audience is**, **how long** and **what example** to use.

### A simple formula: R-T-C-F

| Letter | Stands for | Example |
|--------|-----------|---------|
| **R** | **Role**: who should the AI act as? | "You are a Python teacher." |
| **T** | **Task**: what exactly to do | "Explain `for` loops." |
| **C** | **Context**: background / audience | "The student is a total beginner." |
| **F** | **Format**: how the answer should look | "Under 100 words, with 1 code example." |

### More quick tips

1. **Be specific.** "Write 3 bullet points" beats "write something".
2. **Give an example** of what you want (this is called *few-shot prompting*).
3. **Ask step by step** for tricky problems: "Think step by step."
4. **Set limits:** word count, tone, language.
5. **Iterate:** if the answer isn't good, improve the prompt and try again.

### Try it yourself ✍️

Write a prompt for:
> "Get the AI to create 5 quiz questions on Python dictionaries."

Then improve your prompt using R-T-C-F and compare the two answers.

---

## Part 5: What exactly is an AI Agent?

### Simple definition

An **AI Agent** is a program that uses an **LLM as its brain** to **think, decide and take actions** (using tools) to complete a goal.

> **LLM** = can **think and talk**
> **AI Agent** = can **think, talk AND do things**

### The agent formula 🧪

> ## AI Agent = LLM + Tools + System Prompt

| Part | Simple meaning | Like a… |
|------|----------------|---------|
| **LLM** 🧠 | The **brain**: understands questions, thinks and writes answers | Brain |
| **Tools** 🛠️ | **Functions** the agent can use to do things the LLM can't do alone | Hands |
| **System Prompt** 📋 | **Instructions** that tell the agent who it is and how to behave | Job description |

Take away any one part and it's not a useful agent:
- No **LLM** → nothing can think or decide
- No **Tools** → it can only talk, not do
- No **System Prompt** → it doesn't know its job or its rules

### Simple example: a "Maths Helper" agent 🧮

Let's build an agent (on paper) that helps students with maths.

**1. LLM (the brain) 🧠**
```
Gemini
```
It understands the student's question and writes a friendly answer.

**2. Tool (the hands) 🛠️**
```
Calculator → does exact maths, e.g. 4583 * 271 = 1241993
```
The LLM is weak at exact maths, so we give it a calculator.

**3. System Prompt (the job description) 📋**
```
You are a friendly maths helper for school students.
Always use the calculator tool for calculations.
Explain the answer in one simple sentence.
```

**Put it together and see it work:**

```
Student: "What is 4583 × 271?"

📋 System prompt says → "use the calculator for calculations"
🧠 LLM thinks        → "This is maths. I'll use the calculator."
🛠️ Tool runs         → calculator(4583 * 271) = 1241993
🧠 LLM replies       → "4583 × 271 = 1,241,993. 🎉"
```

### Same idea in Python 🐍

```python
agent = {
    "llm": "Gemini",                                   # 🧠 brain
    "tools": ["calculator"],                           # 🛠️ hands
    "system_prompt": "You are a friendly maths helper. "
                     "Always use the calculator for calculations.",  # 📋 rules
}
```

> 💡 **Change one part, get a new agent!**
> Keep the same LLM, but change the tools and system prompt:
> - Tools = `get_time` + Calculator, prompt = "You are a helpful assistant" → **today's project** (My First AI Agent)
> - Tools = Web Search, prompt = "You are a research assistant" → a **Research Agent** (Day 2)
> - Tools = Google Sheets, prompt = "You are a task manager" → a **Task Manager Agent** (Day 3)

### Real-life analogy: you and your phone

Imagine someone asks you: *"What's 4,583 × 271, and what time is it?"*

You don't calculate it in your head. You:
1. **Think:** "I need a calculator and a clock."
2. **Act:** open the calculator app → get the answer; look at the clock → get the time.
3. **Reply:** "It's 1,241,993, and the time is 3:45 PM."

That's **exactly** what an AI agent does. The LLM is your brain, and the **tools** are your calculator and clock.

### The agent loop: Think → Act → Observe → Repeat

```
         ┌──────────────┐
         │  User asks   │
         └──────┬───────┘
                ▼
        ┌───────────────┐
   ┌───▶│    THINK      │  "What should I do?"
   │    └───────┬───────┘
   │            ▼
   │    ┌───────────────┐
   │    │     ACT       │  Use a tool (calculator, clock...)
   │    └───────┬───────┘
   │            ▼
   │    ┌───────────────┐
   └────│   OBSERVE     │  Look at the tool's result
        └───────┬───────┘
                ▼  (when done)
        ┌───────────────┐
        │  Final answer │
        └───────────────┘
```

### In Python terms

```python
def ai_agent(question):
    while True:
        decision = llm_think(question, tools_available)

        if decision == "I need a tool":
            result = use_tool(decision.tool_name, decision.inputs)
            question = question + f"\nTool result: {result}"   # observe
        else:
            return decision.final_answer
```

Don't worry, **you won't write this code**. n8n does it for us! But now you know what's happening inside.

---

## Part 6: LLM vs Chatbot vs AI Agent

This is a very common interview question, so make sure you understand it.

| Feature | LLM | Chatbot | AI Agent |
|---------|-----|---------|----------|
| **What is it?** | The "brain" (a model) | An app to chat with | A system that achieves goals |
| **Talks in text** | ✅ | ✅ | ✅ |
| **Remembers the conversation** | ❌ (on its own) | ✅ | ✅ |
| **Uses tools (calculator, web, email…)** | ❌ | ❌ usually | ✅ |
| **Makes decisions on its own** | ❌ | ❌ | ✅ |
| **Takes real actions** | ❌ | ❌ | ✅ |
| **Example** | Gemini model via API | A simple website FAQ bot | An assistant that checks your calendar and books a meeting |

### One-line summary each

- **LLM** → *knows* things (brain)
- **Chatbot** → *talks* about things (brain + chat window)
- **AI Agent** → *does* things (brain + memory + tools + decisions)

### Example: "Book me a table for 2 at 8 PM"

- **LLM:** "Here's how you could book a table…" (just text)
- **Chatbot:** "Sure! Please call the restaurant at…" (still just text)
- **AI Agent:** *checks restaurant availability → books it → replies:* "Done! Table for 2 booked at 8 PM." ✅

---

## Part 7: Basic components of an AI Agent

Every AI agent is made of a few building blocks. Think of building a robot assistant:

| Component | Robot analogy | What it does | In today's project |
|-----------|---------------|--------------|--------------------|
| **1. LLM (Brain)** | 🧠 Brain | Understands, thinks, decides | Gemini model |
| **2. Instructions / System Prompt** | 📋 Job description | Tells the agent its role and rules | "You are a helpful assistant…" |
| **3. Tools** | 🛠️ Hands | Let the agent take actions | `get_time`, Calculator |
| **4. Memory** | 📒 Notebook | Remembers past messages | *(Day 2!)* |
| **5. Trigger / Input** | 👂 Ears | How the agent receives a request | Chat message |
| **6. Output** | 🗣️ Mouth | The final reply | Chat response |

```
            User message (Trigger)
                    │
                    ▼
    ┌────────────────────────────────┐
    │            AI AGENT            │
    │                                │
    │   📋 Instructions              │
    │   🧠 LLM (brain)               │
    │   📒 Memory   (Day 2)          │
    │   🛠️ Tools: get_time, calc     │
    └────────────────────────────────┘
                    │
                    ▼
              Final answer
```

---

## Part 8: Introduction to tool calling ⭐ (the most important idea today)

### What is a tool?

A **tool** is simply a **function** that the agent is allowed to use.

You already know how to write one:

```python
from datetime import datetime

def get_time():
    """Returns the current date and time."""
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

def calculator(expression):
    """Calculates a maths expression like '25 * 4 + 10'."""
    return eval(expression)   # simple demo only
```

### What is tool calling?

**Tool calling** = the LLM **decides on its own** which tool to use, and with what inputs, to answer a question.

Important: **the LLM does not run the function itself.** It only *asks* for it to be run. The agent system (n8n) runs it and hands back the result.

### How it works: step by step

**User asks:** *"What is 1234 × 5678?"*

```
1. 🧠 LLM reads the question and the list of tools it has:
      - get_time: "Returns current date and time"
      - calculator: "Does maths calculations"

2. 🧠 LLM decides: "This is maths. I'll use the calculator."
   It sends a request like:
      { "tool": "calculator", "input": "1234 * 5678" }

3. ⚙️ n8n runs the calculator tool  →  result: 7006652

4. 🧠 LLM receives the result and writes a friendly reply:
      "1234 × 5678 = 7,006,652"
```

### Why does the tool description matter?

The LLM chooses a tool by reading its **name and description**, just like a Python **docstring**.

```python
def get_time():
    """Returns the current date and time."""   # ← LLM reads this!
```

✅ Good description → the agent picks the right tool
❌ Vague description → the agent gets confused

### When does the agent use a tool and when not?

| User question | Tool used? | Why |
|---------------|-----------|-----|
| "What is Python?" | ❌ None | The LLM already knows this |
| "What time is it now?" | ✅ `get_time` | The LLM has no clock |
| "What's 98765 × 4321?" | ✅ Calculator | Exact maths is needed |
| "What's today's date and 15% of 2400?" | ✅ Both! | Needs time + maths |

---

## Part 9: Introduction to n8n

### What is n8n?

**n8n** (pronounced *"n-eight-n"*, short for "nodemation") is a **visual workflow automation tool**.

Instead of writing lots of code, you **drag and drop boxes** and **connect them with lines** to build automations and AI agents.

> Think of it like **LEGO for automation**. Each block does one job, and you snap them together.

### Three key words

#### 1. Node: a single step / block

A **node** is one box that does **one job**.

Python analogy: **a node is like a function.**

Examples of nodes:
- "Receive a chat message"
- "AI Agent"
- "Send an email"
- "Add a row to Google Sheets"

#### 2. Trigger: what starts the workflow

A **trigger** is a special node that **starts** the workflow when something happens.

Python analogy: like the `if __name__ == "__main__":` line, or a button click that runs your program.

Examples:
- **Chat Trigger:** starts when someone sends a chat message (we use this today)
- **Schedule Trigger:** starts every day at 9 AM
- **Manual Trigger:** starts when you click "Test workflow"

#### 3. Workflow: the full chain of nodes

A **workflow** is all your nodes **connected together**, from trigger to final result.

Python analogy: a **workflow is like your full program / script**, made of many function calls in order.

```
[ Chat Trigger ] ──▶ [ AI Agent ] ──▶ (reply in chat)
                          │
              ┌───────────┼────────────┐
              ▼           ▼            ▼
        [ Gemini ]  [ get_time ]  [ Calculator ]
         (brain)       (tool)        (tool)
```

### Python ↔ n8n cheat sheet

| Python | n8n |
|--------|-----|
| Function | Node |
| Function call order | Connections (lines between nodes) |
| Program / script | Workflow |
| Running the program | Trigger fires |
| Return value | Node output (data passed to the next node) |

### Why n8n for this bootcamp?

- ✅ Very little coding needed
- ✅ You can **see** your agent's logic
- ✅ Built-in **AI Agent** node
- ✅ Hundreds of ready-made integrations (Gmail, Google Sheets, Slack…)
- ✅ Free to start

---

## Part 10: Connecting an LLM with n8n

In n8n, the **AI Agent** node needs a **brain** plugged into it. This is called a **Chat Model** sub-node.

### Steps (overview)

1. Add an **AI Agent** node to the workflow.
2. Click the **Chat Model** connection under it (the "+" below the node).
3. Choose a model, e.g. **Google Gemini Chat Model**.
4. Create a **credential**: paste your Gemini **API key** (get it from Google AI Studio).
5. Pick the model name from the dropdown.
6. Done! The agent now has a brain. 🧠

> 💡 The AI Agent node is like a **body**. The Chat Model is the **brain** you plug into it. The Tools are the **hands** you attach to it.

---

## Part 11: Hands-on project, "My First AI Agent"

### Goal

Build an AI agent that:
- Answers general questions (using the LLM's knowledge)
- Uses a **get_time()** tool to tell the current date and time
- Uses a **Calculator** tool to do maths correctly

### Workflow design

```
[ When chat message received ]  ──▶  [ AI Agent ]
                                         │
                       ┌─────────────────┼──────────────────┐
                       ▼                 ▼                  ▼
               [ Gemini Chat     [ get_time tool ]   [ Calculator tool ]
                 Model ]
```

### Build steps (summary)

1. **Create a new workflow** in n8n.
2. **Add trigger:** "When chat message received" (Chat Trigger).
3. **Add node:** AI Agent → connect it to the trigger.
4. **Add brain:** Google Gemini Chat Model → add your API key.
5. **Add tool 1:** Calculator tool.
6. **Add tool 2:** a get_time tool (e.g. a small Code tool that returns the current date/time), with a clear description such as *"Use this to get the current date and time."*
7. **Add a system message** in the AI Agent options, for example:
   > You are a friendly assistant. Answer questions simply and clearly.
   > Use the get_time tool whenever the user asks about the current date or time.
   > Use the calculator tool for any maths calculation.
8. Click **Open chat** and test!

### Test questions to try

| Question | Expected behaviour |
|----------|--------------------|
| "Hi! What is an AI agent?" | Answers directly, no tool |
| "What's the time right now?" | Uses **get_time** |
| "What is 4583 × 271?" | Uses **Calculator** → 1,241,993 |
| "What's today's date, and what is 18% of 2500?" | Uses **both** tools |

> 🔍 **Tip:** after each test, open the agent's **logs** in n8n to see *which tool was called and with what input*. This is tool calling in action!

---

## Recap: today in 10 lines

1. **LLM** = a program that learned language by reading huge amounts of text.
2. It works by **predicting the next word**, again and again.
3. It reads text as **tokens**.
4. **ChatGPT, Gemini, Claude** are apps built on LLMs. We use their LLMs through **API keys**.
5. **Prompt** = input to an LLM. **Prompt engineering** = writing it clearly (Role, Task, Context, Format).
6. LLMs **can't** know the time, can't reliably do exact maths, and can't take actions on their own.
7. **AI Agent** = LLM + instructions + tools (+ memory), working in a **Think → Act → Observe** loop.
8. **Tool** = a function the agent can use. **Tool calling** = the LLM choosing which tool to use.
9. **n8n:** **Node** = a step, **Trigger** = what starts it, **Workflow** = the full chain.
10. We built an agent with **get_time** and **Calculator** tools! 🎉

---

## Quick quiz

1. What does an LLM do at its core?
   *Answer: predicts the next word (token), repeatedly.*

2. Why can't an LLM tell you the current time by itself?
   *Answer: it has no clock or live data. It only knows what it learned in training.*

3. What is the difference between a chatbot and an AI agent?
   *Answer: an agent can decide and use tools to take actions. A chatbot mostly just talks.*

4. In R-T-C-F, what do the letters stand for?
   *Answer: Role, Task, Context, Format.*

5. In tool calling, who actually runs the tool: the LLM or n8n?
   *Answer: n8n (the system). The LLM only decides which tool to call and with what input.*

6. In n8n, what is a trigger?
   *Answer: the node that starts the workflow (e.g. a chat message arriving).*

7. A Python function is most similar to which n8n concept?
   *Answer: a node.*

---

## Key terms (glossary)

| Term | Simple meaning |
|------|----------------|
| **LLM** | A model trained on lots of text that can understand and write language |
| **Token** | A small chunk of text the LLM reads (≈ ¾ of a word) |
| **Prompt** | The input text you give to an LLM |
| **Prompt engineering** | Writing prompts clearly to get better answers |
| **System prompt** | Background instructions that set the AI's role and rules |
| **Hallucination** | When an AI confidently says something false |
| **API key** | A secret password to use an AI service from your code/app |
| **AI Agent** | An LLM-powered system that thinks, decides and uses tools |
| **Tool** | A function the agent can use (calculator, clock, web search…) |
| **Tool calling** | The LLM deciding which tool to use and with what input |
| **n8n** | A visual drag-and-drop tool for building workflows and agents |
| **Node** | One step/block in an n8n workflow |
| **Trigger** | The node that starts a workflow |
| **Workflow** | All connected nodes, from start to finish |

---

## Coming up on Day 2 👀

Our agent today **forgets** everything after each message, and it **can't search the internet**.
Tomorrow we fix that by adding:
- 📒 **Memory**, so it remembers the conversation
- 🌐 **Web Search + Wikipedia**, so it can look up fresh information

See you tomorrow! 🚀
