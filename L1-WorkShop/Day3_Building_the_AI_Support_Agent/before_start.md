# Day 3 – Before you start

## What is Day 3 about?

On Day 3, you build a **real customer support agent** for ShopAnywhere.

On Day 2, you saved the FAQ in Pinecone and chatted with it inside n8n. Today, you connect it to **real chat channels** and **save every conversation**, like a real support team does.

## What happens when a customer sends a message?

1. **The customer asks a question** on the **website chat** or on **Telegram**.
2. **The agent answers.** It searches the FAQ in Pinecone and writes a short, friendly answer. It also says which file the answer came from (the **source**).
3. **The agent remembers the conversation.** Messages are saved in a **Postgres database**, so follow-up questions make sense. Each customer's conversation is kept separate.

   > **What is a follow-up question?** It's a question that depends on what was said before. For example:
   >
   > - Customer: "How many days do I have to return shoes?"
   > - Agent: "You can return them within 30 days of delivery."
   > - Customer: "**What about electronics?**"
   >
   > The last question doesn't say "return". It only makes sense if you remember the first question.
   >
   > - **With memory:** the agent knows the customer still means returns, and answers "Electronics can be returned within 10 days."
   > - **Without memory:** the agent only sees "What about electronics?" and doesn't know what the customer wants.
4. **The answer is cleaned up.** A second AI step puts the answer and its sources into neat, separate fields.

   > **What does "cleaned up" mean?** The agent writes its reply as one block of text, with the answer and the source mixed together:
   >
   > ```
   > You can return most items within 30 days of delivery.
   > Sources: shopanywhere_faq.pdf
   > ```
   >
   > The database needs them in **separate** columns. So the **Format reply** step splits the reply into two fields:
   >
   > | Field | Value |
   > |---|---|
   > | `answer` | You can return most items within 30 days of delivery. |
   > | `sources` | shopanywhere_faq.pdf |
   >
   > It's the same answer, just sorted into clear parts. The customer gets only the `answer` part. The ticket saves both parts, each in its own column.
5. **The question gets a topic.** For example `payments`, `returns_refunds` or `orders_delivery`. This is called its **category**.
6. **Everything is saved as a ticket.** The question, answer, sources and category are saved in the database.
7. **The customer gets the answer** on the same channel they used.

## Why save tickets?

A **ticket** is a record of one customer question and our answer. Tickets let the support team:

- look back at any conversation, for example when a customer complains
- check whether the agent's answers were correct
- see how many questions come in each day

## Why add a category?

The category shows **what kind of question** it was. It helps the team:

- see which topics customers ask about most
- quickly find all the questions about one topic
- spot problems early. For example, many `orders_delivery` questions in one day may mean deliveries are late.

## What you need today

- Your **Pinecone** index from Day 2 (`shopanywhere-kb-legacy`), with the FAQ already in it
- A free **Supabase** account, for the Postgres database
- A **Telegram** account, to create your bot
- Your **OpenAI** API key

## In one line

A customer asks a question on the website or Telegram. The agent answers from the FAQ and remembers the chat, and every conversation is saved as a ticket with its topic.
