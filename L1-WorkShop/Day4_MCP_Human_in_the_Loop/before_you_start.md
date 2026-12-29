# Day 4 – Before you start

Till Day 3, our agent could only answer general questions from the FAQ. But customers also ask things like "where is my order?" or "I want a refund". The FAQ can't answer that. The answer is in the company's own system.

So today we connect the agent to ShopAnywhere's system, and we also teach it when it should stop and ask a person.

## The backend

Think of ShopAnywhere as a real company with its own system. I've put that system online for our class: a Python backend with a database of customers, orders, payments, returns, refunds and support tickets. The data is made up, but it works like the real thing. If the agent creates a refund, it's actually saved.

You don't work with this data directly. Only your n8n agent talks to it, using an agent key. When I ask the agent about any order or ticket in class, it answers from this data.

Everyone uses the same data. So if you refund an order, it's refunded for the whole class. I'll reset the data before each session.

## What the agent will do

A normal question about an order, for example:

> Customer: Where is my order SA-1002?
> Agent: Your bedsheet set has shipped with Delhivery. Tracking number DL100200200IN, it should reach you in 2 days.

The agent looks this up in the backend. It doesn't guess.

Something that involves money:

> Customer: I want a refund for SA-1001.
> Agent: This needs a quick check by our team. I'll reply here once they decide.
>
> (The manager gets an email, clicks Approve, and the backend creates the refund.)
>
> Agent: Your refund of Rs. 2,499 has been approved.

And when the rules don't allow it:

> Customer: I want to return SA-1006.
> Agent: Sorry, the 30-day return window for this order is over, so it can't be returned.

## Keep these ready

- Backend address and agent key (I'll share them in class)
- Your Day 3 setup: OpenAI, Pinecone, Supabase and the Telegram bot
- A Slack workspace with a channel, for example `#support-escalations`
- Your Gmail account (approval emails will come here)
- Your n8n address, like `yourname.app.n8n.cloud`
