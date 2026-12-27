# Day 3 – Building the AI Support Agent

**From knowledge base to a working support agent**

**Hands-on project:** ShopAnywhere Support Agent v1. It answers from company documents, remembers conversations and logs every conversation as a ticket.

**Learning outcome:** Build a complete RAG support agent connected to a database and real chat channels.

**Files:** `day3_support_agent_v1.json` and `setup.sql`

---

## 1. What you will build today

On Day 2, you saved the ShopAnywhere FAQ in Pinecone. Today, you build a **support agent** that uses it.

This is what happens when a customer sends a message:

1. The customer writes on the **website chat** or on **Telegram**.
2. The agent **searches** the FAQ in Pinecone.
3. The agent **writes an answer** and says which file the answer came from.
4. The agent **remembers** the conversation, so follow-up questions make sense.
5. The workflow finds the **topic** of the question, for example "payments".
6. The workflow **saves** the question and answer in a database, as a **ticket**.
7. The customer gets the answer on the **same channel** they used.

This picture shows the workflow from left to right:

```
Website chat ─┐
              ├─► Customer message ─► Support Agent ─► Format reply ─► Classify category
Telegram ─────┘                                                              │
                                                                             ▼
                              Reply ◄── Which channel? ◄── Save ticket ◄── Build ticket
```

The rest of this file explains each part, one by one.

---

## 2. Connecting the knowledge base to the agent as a tool

### What is a tool?

A **tool** is something the agent can **use** to do its job. On Day 1, the agent's tool searched the PDF in n8n's memory. Today, the tool searches **Pinecone**.

The agent decides **by itself** when to use the tool. For a question like "How do I return my shoes?", it uses the tool to search. For "Hi!", it doesn't need to.

### How our workflow does it

The **Pinecone Vector Store** node is connected to the agent's **Tool** slot. Its mode is **Retrieve Documents (As Tool for AI Agent)**.

Important settings:

- **Name:** `faq_documents`. The agent's rules (the system prompt) use this name.
- **Description:** explains what the tool does. The agent reads this to decide when to use it.
- **Pinecone Index:** `shopanywhere-kb-legacy`. This is the **same index** you used on Day 2. That's how the agent finds the PDF you uploaded.
- **Namespace:** `shopanywhere` (in Options). The **same namespace** as Day 2.
- **Limit:** 4. Each search returns the 4 best-matching chunks.

The **Embeddings OpenAI** node turns the question into a vector for the search. It must use the **same model** as Day 2: `text-embedding-3-small`.

You don't upload anything today. The PDF is already in Pinecone from Day 2.

---

## 3. A system prompt for accurate answers with sources

### What is a system prompt?

The **system prompt** is the list of **rules** you give the agent. The agent follows these rules for every message.

### What is a grounded answer?

A **grounded** answer is based **only** on the company's documents. The agent doesn't guess or make things up. This matters for support, because a wrong answer can upset a customer.

### What our rules say

Our system prompt tells the agent to:

1. act as a friendly ShopAnywhere support staff member, using "we" and "our"
2. **always search** the FAQ first
3. answer **only** from what it finds
4. say sorry and point to the support team if it can't find the answer
5. politely refuse questions that aren't about ShopAnywhere
6. use earlier messages in the chat, so follow-up questions make sense
7. **add its sources** at the end of the answer

### What are sources?

A **source** is the file an answer came from.

Every chunk in Pinecone has a `source` field with its file name, for example `shopanywhere_faq.pdf`. When the agent searches, it sees this file name. Our rules ask it to end the answer like this:

```
You can return most items within 30 days of delivery.
Sources: shopanywhere_faq.pdf
```

Sources help the customer trust the answer. They also help you check where the answer came from.

---

## 4. Persistent memory with PostgreSQL

### What is memory?

**Memory** means the agent remembers earlier messages in the conversation.

For example:
- The customer asks: "How many days do I have to return shoes?"
- Then asks: "What about electronics?"

To answer the second question, the agent must remember that the customer is asking about **returns**.

### What is persistent memory?

On Day 1, **Simple Memory** kept the conversation in n8n's memory. When n8n restarted, the conversation was lost.

**Persistent** memory is saved in a **database**, so it is **not lost**. The agent still remembers the conversation after a restart, or the next day.

### What is PostgreSQL?

**PostgreSQL** (often called **Postgres**) is a database. It stores data in **tables**, with rows and columns. You will use it for two things today: memory and tickets.

### What is a session ID?

Many customers can chat at the same time. Each conversation needs its **own** memory, so customers never see each other's messages.

A **session ID** is a unique name for **one conversation**. Every message is saved with its session ID. When a new message comes in, the agent only loads the messages with the **same** session ID.

In our workflow:
- **Website chat:** each chat window gets its own session ID automatically.
- **Telegram:** the session ID is `telegram-` plus the customer's Telegram chat ID, for example `telegram-123456789`.

### How our workflow does it

The **Postgres Chat Memory** node is connected to the agent's **Memory** slot. Its settings:

- **Session ID:** comes from the **Customer message** node
- **Table Name:** `n8n_chat_histories`. The node creates this table **by itself**, the first time it runs.
- **Context Window Length:** 10. The agent reads the last 10 messages of the conversation.

---

## 5. Structured output: turning the reply into clean JSON

### What is JSON?

**JSON** is a simple way to write data as **names and values**. For example:

```json
{
  "answer": "You can return most items within 30 days of delivery.",
  "sources": ["shopanywhere_faq.pdf"],
  "category": "returns_refunds"
}
```

Here, `answer`, `sources` and `category` are the **names**. The text after each one is its **value**.

### What is structured output?

The agent's reply is just text. But to save a ticket, we need each piece of information in its **own field**: the answer, the sources and the category.

**Structured output** means data in a **fixed shape**, like the JSON above. Other nodes can then use each field easily.

### Why do we use a separate formatting step?

We could ask the agent to reply in JSON directly. But the agent already has a lot to do: search, remember and answer. If we also ask for perfect JSON, it often makes mistakes, like a missing field.

So we split the work into **two steps**:

1. The **AI Agent** only answers the customer.
2. A separate **Basic LLM Chain** turns that answer into JSON.

Each step does **one simple job**, so the result is much more reliable.

### How our workflow does it

**Basic LLM Chain** (`Format reply`) is a simple AI step. It sends one prompt to the AI model and gets one result back. It has no tools and no memory.

Our prompt asks it to split the agent's reply into:
- `answer`: the reply text, without the "Sources:" line
- `sources`: a list of the file names from the "Sources:" line

**Structured Output Parser** is connected to the Basic LLM Chain. It tells the AI model **exactly what shape** the JSON must have, using this example:

```json
{
  "answer": "You can return most items within 30 days of delivery.",
  "sources": ["shopanywhere_faq.pdf"]
}
```

It also checks the result, so the JSON always has these two fields.

The `category` field is added in the next step.

---

## 6. Classifying questions by category

### What is classifying?

**Classifying** means putting something into a **group**. Here, we put each customer question into a **category**, based on its topic.

### Our categories

| Category | Questions about |
|---|---|
| `orders_delivery` | Order status, tracking, shipping, delivery |
| `payments` | Payment methods, Cash on Delivery, failed payments |
| `returns_refunds` | Returns, exchanges, refunds, cancellations |
| `products` | Products, availability, prices, offers |
| `account` | Login, profile, address changes |
| `general` | Greetings, support hours, contact details |
| `Other` | Anything that doesn't fit, including off-topic questions |

### Why is this useful?

The support team can see which topics customers ask about most. They can also quickly find all the questions about one topic, for example all the payment questions.

### How our workflow does it

The **Text Classifier** node (`Classify category`) reads the customer's message and chooses **one** category. Each category has a short **description**, which helps it choose correctly.

The Text Classifier has **one output for each category**. In our workflow, **all outputs go to the same next node**. We only want to **save** the category, not send each category somewhere different.

**Include Confidence Scores** is turned on. This adds the chosen category to the data, as `classification.category`, so the next node can save it.

---

## 7. Saving support tickets to PostgreSQL

### What is a support ticket?

A **support ticket** is a record of a customer's message and our reply. Support teams use tickets to check past conversations and track problems.

We save **one ticket for every message**.

### The tickets table

Tickets are saved in a Postgres table called `support_tickets`. Each ticket is one **row**:

| Column | What it holds | Example |
|---|---|---|
| `id` | A number for the ticket (added automatically) | 1 |
| `created_at` | When it was saved (added automatically) | 2026-12-27 10:30 |
| `session_id` | Which conversation it belongs to | `telegram-123456789` |
| `channel` | Where the message came from | `telegram` or `web` |
| `customer_message` | The customer's question | "How do I return my shoes?" |
| `answer` | Our reply | "You can return most items within 30 days..." |
| `sources` | The files the answer came from | `shopanywhere_faq.pdf` |
| `category` | The topic | `returns_refunds` |

You create this table **once**, by running `setup.sql` in your database.

### How our workflow does it

1. **Build ticket** collects all the values into one item. Each field name is the same as a column name.
2. **Save ticket (Postgres)** adds that item to the table as a new row. Its mapping mode is **Map Automatically**: each field goes into the column with the **same name**.

So the field names in Build ticket must match the column names **exactly**.

### Two tables, two jobs

| Table | Who creates it | What it's for |
|---|---|---|
| `n8n_chat_histories` | The Postgres Chat Memory node, automatically | The agent's **memory** |
| `support_tickets` | You, with `setup.sql` | **Records** for the support team |

---

## 8. Connecting the agent to website chat and Telegram

### What is a trigger?

A **trigger** is the node that **starts** a workflow. Our workflow has **two triggers**, one for each channel:

- **When chat message received** (Chat Trigger): starts when someone writes in the **website chat**.
- **Telegram Trigger**: starts when someone writes to your **Telegram bot**.

### Making both channels look the same

Each trigger sends the message in a different format. The **Customer message** node puts both into the **same four fields**:

| Field | What it holds |
|---|---|
| `chatInput` | The customer's message |
| `channel` | `web` or `telegram` |
| `sessionId` | The conversation's session ID |
| `telegramChatId` | The customer's Telegram chat ID (empty for website chat) |

After this node, the rest of the workflow works the **same way** for both channels.

### Sending the reply to the right place

At the end, the **Which channel?** node checks the `channel` field:

- If it's `telegram`, **Reply on Telegram** sends the answer to the customer's Telegram chat.
- If it's `web`, **Reply in website chat** sends the answer back to the chat window.

---

## 9. Setting up PostgreSQL and Telegram

### PostgreSQL with Supabase (free, no card needed)

**Supabase** gives you a free Postgres database in the cloud.

1. Go to **supabase.com** and sign up.
2. Create a **new project**. Choose a region close to you, and set a **database password**. Save the password somewhere safe.
3. When the project is ready, open **SQL Editor** in the menu on the left. Click **New query**.
4. Paste everything from `setup.sql` and click **Run**. This creates the `support_tickets` table.
5. Click **Connect** at the top of the page. Choose the **Session pooler** connection. (It works on all networks, including n8n Cloud.)
6. Copy these details: **Host**, **Port**, **Database**, **User**.
7. In n8n, create a **Postgres** credential. Paste the details, add your **password**, and set **SSL** to **Require**.

> **Tip:** Free Supabase projects pause after a few days without use. If n8n can't connect, open your project in Supabase and click **Restore**.

### Telegram bot

1. In Telegram, search for **@BotFather**. Choose the official one, with a blue tick.
2. Send the message `/newbot`.
3. Choose a **name** for your bot, for example "ShopAnywhere Support".
4. Choose a **username**. It must end in `bot`, for example `shopanywhere_yourname_bot`.
5. BotFather sends you a **token**: a long code. Copy it.
6. In n8n, create a **Telegram API** credential and paste the token.

> ⚠️ **Keep your token and password secret.** Don't share them in chats, screenshots or on GitHub. Anyone with your bot token can control your bot.

---

## 10. n8n nodes you'll use

### Chat Trigger (`When chat message received`)
- **What it does:** starts the workflow when someone writes in the website chat.
- **Response Mode:** When Last Node Finishes. The reply comes from the **Reply in website chat** node.
- **For a real website:** turn on **Make Chat Publicly Available**. n8n then gives you a chat link you can share.

### Telegram Trigger
- **What it does:** starts the workflow when someone writes to your bot.
- **Trigger On:** Message
- **Credential:** Telegram API
- **Note:** to receive Telegram messages all the time, **activate** the workflow with the switch at the top.

### AI Agent (`Support Agent`)
- **What it does:** reads the message, searches the FAQ, uses memory and writes the answer.
- **Prompt:** the customer's message (`chatInput`)
- **System Message:** our rules (section 3)
- **Connected to:** OpenAI Chat Model, Postgres Chat Memory and the Pinecone tool

### Postgres Chat Memory
- **What it does:** saves and loads the conversation in Postgres.
- **Session ID:** from the Customer message node
- **Table Name:** `n8n_chat_histories`
- **Context Window Length:** 10
- **Credential:** Postgres

### Pinecone Vector Store (`knowledge base`)
- **What it does:** the agent's search tool (section 2).
- **Mode:** Retrieve Documents (As Tool for AI Agent)
- **Pinecone Index:** `shopanywhere-kb-legacy`
- **Namespace:** `shopanywhere`
- **Credential:** Pinecone API

### Basic LLM Chain (`Format reply`)
- **What it does:** turns the agent's reply into JSON with `answer` and `sources`.
- **Require Specific Output Format:** On (the Structured Output Parser is connected)

### Structured Output Parser
- **What it does:** sets the shape of the JSON, using an example, and checks the result.
- **Schema Type:** Generate From JSON Example

### Text Classifier (`Classify category`)
- **What it does:** chooses the category of the customer's message.
- **When No Clear Match:** Output on Extra, 'Other' Branch
- **Include Confidence Scores:** On

### Postgres (`Save ticket`)
- **What it does:** adds one row to the `support_tickets` table.
- **Operation:** Insert
- **Table:** `support_tickets`
- **Mapping Column Mode:** Map Automatically
- **Credential:** Postgres

### Telegram (`Reply on Telegram`)
- **What it does:** sends the answer to the customer's Telegram chat.
- **Chat ID:** from the Customer message node
- **Append n8n Attribution:** Off. Otherwise every message ends with "This message was sent automatically with n8n".

### Helper nodes
- **Edit Fields** (`Customer message`, `Build ticket`, `Reply in website chat`): creates fields with the values we need.
- **IF** (`Which channel?`): sends the reply to the right channel.
- **OpenAI Chat Model:** the AI model for the agent.
- **OpenAI Chat Model (helpers):** the AI model for the Format reply and Classify category steps.
- **Embeddings OpenAI:** turns the question into a vector for the Pinecone search.

---

## 11. Hands-on project: ShopAnywhere Support Agent v1

### Before you start
Check that the Day 2 PDFs are still in Pinecone. At app.pinecone.io, open the index `shopanywhere-kb-legacy`. The `shopanywhere` namespace should have records.

### Step 1: Set up the database
1. Create your Supabase project and run `setup.sql` (section 9).
2. In Supabase, open **Table Editor**. You should see the `support_tickets` table. It's empty for now.

### Step 2: Create your Telegram bot
1. Create the bot with **@BotFather** and copy the token (section 9).

### Step 3: Import and connect the workflow
1. In n8n, import `day3_support_agent_v1.json`.
2. Create these credentials and select them in the matching nodes:

| Credential | Select it in |
|---|---|
| **OpenAI** | OpenAI Chat Model, OpenAI Chat Model (helpers), Embeddings OpenAI |
| **Pinecone API** | Pinecone Vector Store (knowledge base) |
| **Postgres** | Postgres Chat Memory, Save ticket (Postgres) |
| **Telegram API** | Telegram Trigger, Reply on Telegram |

3. Open the **Save ticket (Postgres)** node once, so n8n loads the table's columns.

### Step 4: Test in the website chat
1. Click **Open chat**. Ask these questions, one after another:

| Question | What you should see |
|---|---|
| Hi! | A warm greeting. Category `general`. |
| Do you accept Cash on Delivery? | Yes, up to Rs. 10,000. Category `payments`. |
| How many days do I have to return shoes? | 30 days. Category `returns_refunds`. Ends with a Sources line. |
| What about electronics? | 10 days. The agent understands you still mean returns. This shows **memory** works. |
| Where is my order SA-1001? | It can't look up real orders yet, so it answers from the FAQ (for example, how to track an order) or points to the support team. Category `orders_delivery`. |
| What is the capital of France? | A polite refusal. Category `Other`. |

2. After each question, open the execution and click **Build ticket**. Check the `answer`, `sources` and `category` fields.

### Step 5: Test on Telegram
1. **Activate** the workflow with the switch at the top.
2. In Telegram, search for your bot's username. Press **Start**.
3. Ask a question. The bot should reply within a few seconds.

### Step 6: Check the database
In Supabase, open **SQL Editor**. Run this to see all tickets, newest first:

```sql
SELECT * FROM support_tickets ORDER BY created_at DESC;
```

You should see one row for each message, with its channel and category.

Then run this to see the agent's memory:

```sql
SELECT * FROM n8n_chat_histories ORDER BY id DESC;
```

Messages from the website and from Telegram have **different session IDs**.

### Step 7: Check that memory is permanent
Restart n8n, or wait until tomorrow. Then send a follow-up question in the same Telegram chat. The agent still remembers your earlier messages, because they are saved in Postgres.

### If something goes wrong

| Problem | What to do |
|---|---|
| n8n can't connect to Postgres | Use the **Session pooler** details from Supabase, and set SSL to **Require**. If your project is paused, restore it in Supabase. |
| "relation support_tickets does not exist" | The table isn't there yet. Run `setup.sql` in Supabase. |
| Save ticket says a column doesn't exist | The field names in **Build ticket** must match the table's column names exactly. |
| The Telegram bot doesn't reply | Activate the workflow. Check that the Telegram credential is selected in both Telegram nodes. |
| Telegram error "chat not found" | The Chat ID is wrong. It must come from the Customer message node. |
| `category` shows `unknown` | Turn on **Include Confidence Scores** in the Text Classifier. If you can't find this option, your n8n version is too old. Update n8n. |
| The agent says it couldn't find anything | Check that the Day 2 PDFs are in `shopanywhere-kb-legacy`, namespace `shopanywhere`, and that you use the same embedding model as Day 2. |
| The agent forgets earlier messages | Check that Postgres Chat Memory gets its session ID from the Customer message node. |
| There's no Sources line in the answer | The agent didn't search. That's normal for greetings and off-topic questions. |
