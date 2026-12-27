# Day 3 – Nodes and Questions

Every node in the Day 3 workflow, then answers to common questions.

Workflow file: `day3_support_agent_v1.json`

---

## What are we building today?

A **real support agent** for ShopAnywhere. When a customer sends a message:

1. The customer asks a question on our **website chat** or on **Telegram**.
2. Our agent **searches the FAQ** in Pinecone and **answers**. It also tells us which file the answer came from.
3. The agent **remembers** the conversation, using a **Postgres** database.
4. We give each question a **topic** (we call it a category), like `payments`.
5. We **save everything as a ticket**, and send the answer back on the **same channel**.

The workflow, from left to right:

```
Website chat ─┐
              ├─► Customer message ─► Support Agent ─► Format reply ─► Classify category
Telegram ─────┘                                                              │
                                                                             ▼
                              Reply ◄── Which channel? ◄── Save ticket ◄── Build ticket
```

---

## The nodes, one by one

### 1. When chat message received (Chat Trigger)
Starts the workflow when someone writes in the **website chat**. It gives us two things: the message (`chatInput`) and an ID for the conversation (`sessionId`).

**Response Mode** is **When Last Node Finishes**. That means the chat waits and shows whatever our last node returns. In our case, that's the answer from **Reply in website chat**.

### 2. Telegram Trigger
Starts the workflow when someone writes to our **Telegram bot**. It gives us the message text, the chat ID and the sender's name.

Set **Trigger On** to **Message** and add your Telegram credential (your bot token). To get messages all the time, **activate** the workflow.

### 3. Customer message (Edit Fields)
The website and Telegram send their data in different formats. Here, we turn both into the **same four fields**:

- `chatInput`: the customer's question
- `channel`: `web` or `telegram`
- `sessionId`: the name of this conversation (Telegram ones look like `telegram-123456789`)
- `telegramChatId`: where to send the Telegram reply (empty for website messages)

After this node, everything works the same way for both channels.

### 4. Support Agent (AI Agent)
The agent reads the question, **decides** whether it needs to search the FAQ, and then writes the answer with its sources.

Its rules are in the **System Message**: be friendly, always search first, only answer from the FAQ, add sources, and politely refuse off-topic questions.

It's connected to three things: the **OpenAI Chat Model**, **Postgres Chat Memory** and the **Pinecone** tool. Its answer comes out in a field called `output`.

### 5. OpenAI Chat Model
The AI model the agent uses to understand questions and write answers. We use **gpt-5-mini** with **Reasoning Effort** set to **Low**, which keeps it quick and cheap.

### 6. Postgres Chat Memory
Gives the agent **memory**. It saves every message in Postgres, and when a new message comes in, it loads the earlier ones from the same conversation.

- **Session ID** comes from Customer message. This keeps every customer's chat separate.
- **Table Name** is `n8n_chat_histories`. The node creates it by itself.
- **Context Window Length** is 10, so the agent reads the last 10 messages.

### 7. Pinecone Vector Store (knowledge base)
The agent's **search tool**. It finds the 4 chunks of our FAQ that best match the question.

Make sure the **Pinecone Index** is `shopanywhere-kb-legacy` and the **Namespace** is `shopanywhere`, the same as Day 2. The tool's name is `faq_documents`. The system message uses that name, so don't change it.

### 8. Embeddings OpenAI
Turns the question into numbers (a vector), so Pinecone can search by meaning. It has to be the **same model** we used on Day 2: `text-embedding-3-small`.

### 9. Format reply (Basic LLM Chain)
The simplest AI node: it sends **one prompt** and gets **one answer** back. No tools, no memory, no decisions.

We use it to split the agent's reply into clean JSON, with `answer` and `sources`. **Require Specific Output Format** is turned on, which is what lets us connect the parser below.

### 10. OpenAI Chat Model (helpers)
A second AI model, shared by **Format reply** and **Classify category**. One model can be connected to more than one node.

### 11. Structured Output Parser
Makes sure the Format reply step always gives us JSON in the **exact shape** we want. We give it an example:

```json
{
  "answer": "You can return most items within 30 days of delivery.",
  "sources": ["shopanywhere_faq.pdf"]
}
```

It tells the AI to follow this shape, and then checks that it did.

### 12. Classify category (Text Classifier)
Reads the customer's question and puts it into **one category**:

- `orders_delivery`: order status, tracking, delivery
- `payments`: payment methods, Cash on Delivery
- `returns_refunds`: returns, refunds, cancellations
- `products`: what we sell, prices, offers
- `account`: login, profile, address changes
- `general`: greetings, support hours, contact details
- `Other`: anything else, including off-topic questions

**Include Confidence Scores** is on, so the chosen category gets added to our data as `classification.category`.

It has one output for each category, but we connect **all of them** to Build ticket. We only want to save the category, not send questions to different places.

### 13. Build ticket (Edit Fields)
Collects everything for the ticket: `session_id`, `channel`, `customer_message`, `answer`, `sources` and `category`.

⚠️ The field names must match the column names in our table **exactly**, or the next step won't work.

### 14. Save ticket (Postgres)
Adds the ticket as a new row in the `support_tickets` table. **Operation** is **Insert**, and **Mapping Column Mode** is **Map Automatically**, so each field goes into the column with the same name.

### 15. Which channel? (IF)
An IF node asks a yes/no question. Ours asks: "Is `channel` equal to `telegram`?"
- **Yes (true)** → Reply on Telegram
- **No (false)** → Reply in website chat

### 16. Reply on Telegram (Telegram)
Sends the answer back to the customer on Telegram. The **Chat ID** tells it who to send to (from Customer message), and the **Text** is our answer from Build ticket.

**Append n8n Attribution** is off. Otherwise, every message ends with "This message was sent automatically with n8n".

### 17. Reply in website chat (Edit Fields)
Puts the answer in a field called `output`. That's the field the website chat shows to the customer.

---

## Questions

### About the project

**Q: Why do we save every question as a ticket?**
A ticket is a record of a question and our answer. With tickets, a support team can look back at any conversation (for example, if a customer complains), check whether the agent answered correctly, and see how busy they are each day.

**Q: And why do we add a category?**
It tells us what kind of question it was. Then we can see which topics people ask about most, and find all the questions on one topic quickly. It also helps us spot problems. For example, if we suddenly get lots of `orders_delivery` questions, deliveries might be running late.

**Q: What do you mean by "follow-up questions make sense"?**
A follow-up question depends on what was said before. For example:
- Customer: "How many days do I have to return shoes?"
- Agent: "You can return them within 30 days of delivery."
- Customer: "**What about electronics?**"

The last question doesn't even say "return". It only makes sense if you remember the first one. With memory, the agent knows it's about returns and answers "10 days". Without memory, it doesn't know what the customer means.

**Q: What does "the answer is cleaned up" mean?**
The agent gives us its reply as one block of text:
```
You can return most items within 30 days of delivery.
Sources: shopanywhere_faq.pdf
```
The Format reply step splits it into two separate fields: `answer` ("You can return most items within 30 days of delivery.") and `sources` ("shopanywhere_faq.pdf"). That way, we can save each one in its own column. The customer only sees the answer.

### About the Customer message node

**Q: How do those expressions in Customer message work?**
`$json` means "the data that came into this node". Three symbols do most of the work:
- `??` means "if this is empty, try the next one". For example: `$json.chatInput ?? $json.message?.text`
- `?.` means "only look inside if it's there". It stops errors when a field is missing.
- `A ? B : C` means "if A is true, use B, otherwise use C". For example: `$json.message ? 'telegram' : 'web'`

If the data has a `message` part, it came from Telegram. If not, it came from the website.

**Q: How do the later nodes get these fields?**
They use `$('Customer message').item.json`, for example `$('Customer message').item.json.sessionId`. Because both channels go through Customer message, this works every time.

### About the AI nodes

**Q: Why do we need a Basic LLM Chain? Can't the agent just give us JSON?**
It could, but the agent already has a lot to do: search, remember and answer. If we also ask it for perfect JSON, it often slips up, with a missing field or broken JSON. So we split the work. The agent answers, and the Basic LLM Chain formats. Each one does one simple job, and that makes it reliable.

**Q: Is the Basic LLM Chain also an agent?**
No. The difference:
- A **Basic LLM Chain** always does the same thing: send the prompt, get the answer, done. No decisions, no tools, no memory.
- An **AI Agent** decides what to do. It can choose to search, use memory, and take more than one step.

Rule of thumb: if the job needs decisions, tools or memory, use an agent. If it's a simple job that's the same every time, use a Basic LLM Chain.

**Q: What exactly does the Structured Output Parser do?**
It makes sure the AI gives us JSON in the exact shape we asked for. Before the AI answers, it tells the AI the shape, using our example. After it answers, it checks the result. Without it, the AI might add extra words like "Sure, here's your JSON!" or use different field names, and then our next nodes can't find what they need.

**Q: Where does the JSON end up after Format reply?**
In a field called `output`. So to get the answer, we write `$('Format reply (Basic LLM Chain)').item.json.output.answer`.

**Q: Why do the categories in the Text Classifier have descriptions?**
They help the AI choose the right one. For example, "Can I cancel my order?" goes to `returns_refunds`, because that description mentions cancellations.

**Q: Why do all the Text Classifier's outputs go to the same node?**
Usually, those outputs send questions down different paths. Here we only want to save the category, so they all go to Build ticket.

### About Postgres and Supabase

**Q: What is PostgreSQL?**
It's a **database**: software that saves data in **tables**, with columns and rows. It's free and widely used. Usually called Postgres.

**Q: And what is Supabase?**
Supabase **runs Postgres for us in the cloud**, for free. Nothing to install or manage.

**Q: Why do we need both?**
They're not doing two different jobs. Postgres is the database, and Supabase is just where it lives online. That's why, in n8n, you create a **Postgres** credential, not a "Supabase" one.

**Q: What is SQL doing here?**
SQL is the language we use to talk to a database. We use it for two things:
- to **create our table**, once, with `setup.sql`
- to **look at our data**, for example `SELECT * FROM support_tickets;` ("show me all the rows in this table")

You don't need SQL to save tickets. The Postgres node writes it for you behind the scenes.

**Q: We used Postgres twice. What's the difference?**
- **Postgres Chat Memory** saves the conversation in `n8n_chat_histories`. It creates that table itself. It's for the **agent**, so it can remember.
- **Save ticket (Postgres)** saves one ticket per question in `support_tickets`. We create that table with `setup.sql`. It's for the **support team**, so they have records.

Same database, same credential, just two different tables.

**Q: The SQL Editor says "Untitled query". What should I name it?**
Anything, or leave it. It's only a label in Supabase. The name that matters is the **table** name, `support_tickets`, and that's inside the SQL.

**Q: Supabase asks "Run without RLS" or "Run and enable RLS". Which one?**
Pick **Run and enable RLS**. It locks the table so nobody can read it through Supabase's public web API. n8n still works, because it connects directly with the `postgres` user, which owns the table.

**Q: I ran setup.sql and got "Success. No rows returned". Did it work?**
Yes. Creating a table doesn't return any data, so "no rows" is correct.

**Q: My Table Editor only shows "Create a table". Where's my table?**
That's the start page. Your tables are in the **panel on the left**, under the **public** schema. If you can't see the panel, open it from the sidebar icon. To check it exists, run `SELECT * FROM support_tickets;`. "Success" means it's there.

**Q: I can't find "Session pooler" in Supabase.**
Click **Connect**, go to the **Direct** tab, and change the dropdown to **Session pooler**. Skip the Framework tab: that's for building websites, not for n8n.

**Q: Why Session pooler and not the Direct connection?**
The Direct connection only works on networks that support IPv6, and many (including n8n Cloud) don't. The Session pooler works everywhere.

**Q: What do I fill in for the Postgres credential in n8n?**
- **Host:** the one ending in `pooler.supabase.com`
- **Database:** `postgres`
- **User:** `postgres.` plus your project ID, for example `postgres.abcdefghijklmnop`
- **Password:** your **database password** (not any API key)
- **SSL:** Require
- **Port:** `5432`

**Q: What does "Maximum Number of Connections: 100" mean?**
It's the most connections n8n can have open to the database at once. We only use a few, so you can leave it. Or set it to 10, since Supabase's free plan limits how many it accepts.

**Q: When I choose SSL "Require", it asks for a CA Certificate, Client Private Key and Client Certificate. What do I put there?**
Leave all three empty. Supabase uses your user name and password, not certificates, and the connection is still encrypted. If you get a certificate error, turn on **Ignore SSL Issues**.

**Q: n8n says "Couldn't connect with these settings".**
Check:
1. The **Host** ends in `pooler.supabase.com` (not `db....supabase.co`), with no `postgresql://` at the start.
2. The **User** has the dot and your project ID.
3. The **Password** is your database password. Reset it in Supabase if you forgot it.
4. **Port** is `5432` and **Database** is `postgres`.
5. **SSL** is Require, and **Ignore SSL Issues** is on.
6. Your Supabase project isn't paused. If it is, click **Restore**.

Still failing? Check the full error message below it.

**Q: How can I see the chat history?**
Run this in Supabase's SQL Editor:
```sql
SELECT
  id,
  session_id,
  message->>'type' AS who,
  COALESCE(message->>'content', message->'data'->>'content') AS text
FROM n8n_chat_histories
ORDER BY id;
```
In the `who` column, **human** is the customer and **ai** is our agent. For one conversation, add `WHERE session_id = '...'` before `ORDER BY`.

Easier to read: `SELECT * FROM support_tickets;` shows one row per question, with the answer next to it.

### About Telegram

**Q: How do I use Telegram on Linux?**
The easiest way is **web.telegram.org** in your browser. You can also install the app, for example with `sudo snap install telegram-desktop`.

**Q: How do I log in to web.telegram.org?**
Click **Log in by phone number**, pick your country and type your number. The code comes **inside the Telegram app** on your phone (or by SMS if you don't have Telegram yet). You can also scan the QR code from your phone: **Settings → Devices → Link Desktop Device**. Never share the login code.

**Q: Why do we search for "@BotFather"?**
You do search for it in Telegram: type `BotFather` in the search box. The `@` means it's a username. BotFather is Telegram's **official bot for making bots**, and it's the only way to create one. Pick the one with the **blue tick**. Accounts with similar names are fake.

**Q: How do I connect Telegram to n8n?**
1. Send `/newbot` to **@BotFather** and copy the **token** it gives you.
2. In n8n, open **Telegram Trigger** → **Create new credential** → paste the token → **Save**.
3. Pick the **same** credential in **Reply on Telegram**.
4. **Activate** the workflow.
5. Open your bot in Telegram, click **Start** and ask something.

On n8n Cloud, Telegram can reach n8n with no extra setup.

**Q: The bot isn't replying. What to check?**
- Is the workflow **active**, and did you save it?
- Do both Telegram nodes have your Telegram credential?
- Is another active workflow using the same bot? Deactivate it.
- Open **Executions** in n8n and click any red node to see what went wrong.

**Q: Can we do this with WhatsApp too?**
Yes, but it takes a lot more setup. You need a Meta developer account, a Meta app and a WhatsApp business number (Meta gives you a free test number to practise with). In the workflow, you'd add a **WhatsApp Trigger**, add WhatsApp to **Customer message**, and add a **WhatsApp Business Cloud** node to send the replies. Telegram is much easier to start with.

### About the IF node

**Q: Why do we need an IF node at the end?**
The answer has to go back where the customer wrote. The IF node checks "Is `channel` equal to `telegram`?" and sends the answer to **Reply on Telegram** if yes, or **Reply in website chat** if no.

**Q: Why does the IF node read the channel from Customer message, and not from `$json`?**
By that point, the data coming in is the saved ticket from the Postgres node. Customer message always has our `channel` field, so it's the safest place to read it from.

**Q: What if we add a third channel?**
An IF node only has two paths. For three or more, use a **Switch** node instead. It can have one output for each value: `telegram`, `whatsapp` and `web`.
