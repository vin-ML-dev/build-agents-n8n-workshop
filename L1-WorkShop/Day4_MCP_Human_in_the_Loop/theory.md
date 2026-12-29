# Day 4 – MCP, Human-in-the-Loop and Smart Workflows

Making your agent ready for the real world

**Hands-on project:** ShopAnywhere Support Agent v2 - connect the agent to the company's system using MCP, add human approval, and handle errors.

**Learning outcome:** Build a reliable, connected agent that knows when to ask a human for help.

Read `before_you_start.md` first. Node settings and common problems are in `day4_nodes_and_faq.md`.

---

## 1. Today's workflows

We have 4 workflows today, plus the backend:

- `day4_1_mcp_server.json` - MCP server with 3 read-only tools for the backend
- `day4_2_human_approval.json` - sub-workflow that asks a person and, if they approve, makes the change. It's the only place where data changes.
- `day4_3_support_agent_v2.json` - our support agent, version 2
- `day4_4_error_alerts.json` - posts in Slack when the agent's workflow fails
- `backend/` - the ShopAnywhere backend (I run this one for the class)

How they connect:

```
                       ┌─ MCP Client ──► 4.1 MCP Server ──► ShopAnywhere backend
Customer ─► 4.3 Agent ─┤
                       └─ request_approval ──► 4.2 Human approval ──► Gmail or Slack ──► a person
                                                      └─ if approved ──► ShopAnywhere backend

If 4.3 fails ──► 4.4 Error alerts ──► Slack
```

---

## 2. What is MCP?

An agent needs tools to reach other systems. The problem is that every AI app connects tools in its own way, so if you build a tool for one app, you have to build it again for the next one.

MCP (Model Context Protocol) solves this. It's a standard way to connect AI apps to tools:

- an **MCP server** shares tools
- an **MCP client** uses them

You build the tools once in an MCP server, and any app that supports MCP can use them - our n8n agent, Claude Desktop, Cursor and so on.

---

## 3. MCP Server: sharing our tools

Workflow 4.1 is our MCP server. It's just an MCP Server Trigger with 3 tools connected to it. Each tool sends a request to the backend.

- `get_order` - everything about one order: status, delivery, payment, returns, refunds, and whether it can be returned or cancelled
- `get_customer_orders` - a customer's orders, found by their email
- `get_ticket` - one support ticket

All 3 only **read** data. This is on purpose: the agent can look things up and write replies, but it can't change anything by itself. Every change goes through a person first (section 6).

### How does the AI fill in the tool?

Look at the URL in `get_order`:

```
https://YOUR-BACKEND-ADDRESS/api/orders/{{ $fromAI('order_id', 'The order ID, for example SA-1001', 'string') }}
```

`$fromAI()` means the AI fills this part from the conversation. If the customer writes "where is SA-1002?", the AI puts `SA-1002` there.

### The description is important

The AI decides which tool to use by reading its description. For example, `get_customer_orders` says to use it when the customer gives an email but no order ID. Write descriptions clearly, otherwise the agent picks the wrong tool.

---

## 4. MCP Client: using the tools

In the agent (4.3), the MCP Client node connects to our MCP server's Production URL. After that, the agent can use all 3 tools as if they were its own.

You might ask, why not connect these tools directly to the agent? You can. But with MCP, the same tools work in other apps and other agents too. Add a new tool to the server, and every client gets it.

---

## 5. Sub-workflows

A sub-workflow is a small workflow that another workflow runs. It takes some inputs, does one job, and sends back whatever its last node outputs.

Why split things like this? Each workflow stays small and does one job, so it's easier to understand and test, and you can reuse it somewhere else. This is what we mean by a modular agent.

Our sub-workflow is 4.2, Human approval:

- It starts with an **Execute Sub-workflow Trigger** that has 7 inputs: `action`, `order_id`, `reason`, `customer_message`, `session_id`, `channel`, `telegram_chat_id`.
- The agent runs it through a **Call n8n Workflow Tool** named `request_approval`. The AI fills `action`, `order_id` and `reason` using `$fromAI()`. The other four we take from the Customer message node, because we already know them and don't want the AI to get them wrong.
- It returns `approved` (true/false) and `result` (what happened).

---

## 6. Human-in-the-loop

Human-in-the-loop means a person is part of the workflow. The workflow stops, asks someone, waits for the answer, and then continues.

Our rule is simple: the agent only reads data and writes replies. It never changes anything on its own. Every change needs a person's approval:

| Action | Example | Who approves |
|---|---|---|
| `refund` | "I want my money back for SA-1001" | Manager, on Gmail |
| `return` | "I want to return my earbuds" | Manager, on Gmail |
| `payment_problem` | "Payment failed but money got deducted" | Support team, on Slack |
| `cancel_order` | "Please cancel SA-1003" | Support team, on Slack |

What happens inside 4.2:

1. If the customer is on Telegram, we first tell them we're checking with the team.
2. The **Who approves?** Switch sends refunds and returns to Gmail, and the other two to Slack.
3. The person gets Approve and Decline buttons. The workflow waits here.
4. If they approve, the **Which action?** Switch calls the right backend endpoint and the change is made. If they decline, nothing changes.
5. The result (`approved` and `result`) goes back to 4.3. The **Format reply** step then drafts a short reply from it, and it's sent to the customer.

Why Format reply and not the agent? While 4.2 waits for the person, the agent's run is paused. When it resumes, n8n passes the tool's result straight on, without the agent writing a new reply. So Format reply has two jobs: tidy up the agent's normal replies, and draft the reply after an approval.

So the order is always: read the data → ask for approval → make the change (if approved) → draft the reply → send it.

### The complete flow, step by step

![Approval flow](images/approval_flow.png)

Purple is 4.3 (the agent), orange is 4.2 (approval), green is a change in the backend, red is no change.

**Example 1: refund, approved on Gmail**

Customer: "I want a refund for SA-1020"

```
Customer message
  → Support Agent (4.3)           reads SA-1020 with get_order: paid, delivered
  → request_approval              action = refund, order = SA-1020
  → 4.2 starts
      → Tell customer to wait     "This needs a quick check by our team..."
      → Who approves?             refund → Gmail
      → Ask manager (Gmail)       email with Approve / Decline, the workflow waits

  Manager clicks Approve:
      → Approved? → yes
      → Which action? → refund
      → Create refund             backend creates refund RF-4013
      → Approved result           approved: true, result: "Refund RF-4013 of Rs. 2,799 has been approved..."

  Manager clicks Decline:
      → Approved? → no
      → Declined result           approved: false, the backend is not called

  → back in 4.3
  → Format reply                  writes the message from approved + result
  → Save ticket → Reply on Telegram
```

Approved: "Good news! Your refund RF-4013 of Rs. 2,799 has been approved..."
Declined: "Sorry, our team couldn't approve this request. Nothing has been changed."

**Example 2: cancel order, approved on Slack**

Customer: "Please cancel SA-1003"

```
Customer message
  → Support Agent (4.3)           reads SA-1003 with get_order: Processing
  → request_approval              action = cancel_order, order = SA-1003
  → 4.2 starts
      → Tell customer to wait
      → Who approves?             cancel_order → Slack
      → Ask support team (Slack)  message with Approve / Decline, the workflow waits

  Team clicks Approve:
      → Approved? → yes
      → Which action? → cancel_order
      → Cancel order              backend cancels SA-1003 and creates a refund (it was paid)
      → Approved result           approved: true, result: "Order SA-1003 has been cancelled..."

  Team clicks Decline:
      → Approved? → no
      → Declined result           approved: false, the order stays as it is

  → back in 4.3
  → Format reply → Save ticket → Reply on Telegram
```

What to remember:
- The agent only **reads** (get_order) and **asks** (request_approval). It has no tool that changes data.
- Only 4.2 changes the backend, and only after someone clicks Approve.
- Refunds and returns go to Gmail, cancellations and payment problems go to Slack.
- If the person declines, the backend is never called.
- Either way, 4.2 sends back `approved` and `result`, and Format reply writes the message.

### Send and Wait

The Gmail and Slack nodes use the "Send and Wait" operation. They send a message with buttons, pause the workflow, and continue once the person clicks. The answer comes in `data.approved`. While it's waiting, you'll see the execution as Waiting in n8n.

Test approvals on Telegram. The agent waits until the person decides, and Telegram is fine with that. The website chat can time out if the wait is long.

### What if nobody clicks?

Gmail and Slack wait at most **2 hours** (Options → Limit Wait Time). If nobody clicks by then, the workflow goes on without an answer:
- **Answered?** (If) sees there's no answer and goes to **No answer result**
- No answer result sends back `approved: false` and "Our team couldn't check this request in time. Nothing has been changed..."
- The backend is not called, and the customer is told to contact support or try again later

Without a limit, the workflow would wait forever, and the customer would never hear back.

Also, the agent isn't the only safety check. The backend refuses any change that doesn't come with an approval, so even a mistake in the agent can't change data. And it has its own rules: for example, it won't create a return after the return window is over, even if someone clicks Approve by mistake.

### IF or Switch?

IF is for yes/no with two paths, like "Approved?". Switch is when there are more than two options, like "Which action?".

---

## 7. HTTP requests and webhooks

Systems talk to each other using HTTP requests - one system calls another system's URL and gets a response.

- **HTTP Request:** our workflow calls someone else's URL. Our tools do this when they call the backend.
- **Webhook:** someone else calls our workflow's URL, and that starts the workflow. The MCP Server Trigger works like this - the agent's MCP client calls its URL.

The backend always replies in JSON. This is part of what `get_order` returns for SA-1002:

```json
{
  "ok": true,
  "found": true,
  "order": {
    "order_id": "SA-1002",
    "item": "Cotton bedsheet set",
    "status": "Shipped",
    "courier": "Delhivery",
    "tracking_number": "DL100200200IN",
    "payment_status": "Pay on delivery",
    "can_return": false,
    "return_info": "Only delivered orders can be returned."
  }
}
```

The agent reads this and writes a normal reply from it.

### API key

The backend is company data, so it doesn't answer just anyone. Every request needs the agent key in the `X-API-Key` header:

```
X-API-Key: <agent key>
```

With the agent key, n8n can read data, and make the four changes only when workflow 4.2 says they're approved. Adding, editing or deleting records directly needs a separate admin key, which only I have.

---

## 8. Error handling

Things will fail sometimes - OpenAI is busy, the backend is slow, the internet drops. We handle it in a few ways:

- **Retry On Fail** - the node tries again, 3 times, 2 seconds apart. Most errors only last a moment. It's on for the OpenAI models in 4.3 and the backend nodes in 4.2.
- **Fallback reply** - if the agent still fails, the customer gets "Sorry, something went wrong..." instead of nothing. This works through the agent's On Error setting: Continue (using error output).
- **Error alert** - workflow 4.4 starts with an Error Trigger and posts the details in Slack, so someone can fix it.
- **Never Error** - when the backend says no (for example "order not found"), that's not a real error. With Never Error on, the HTTP node passes the backend's message to the agent, and the agent explains it to the customer.

When the fallback handles an error, n8n counts the run as successful, so 4.4 doesn't send an alert. 4.4 only alerts when a run really fails.

### When 4.4 runs

| Workflow | What fails | Why it isn't caught |
|---|---|---|
| 4.3 | Save ticket (Postgres): wrong table, wrong password, Supabase down | No error output on this node |
| 4.3 | Format reply or Classify category: the helpers model fails 3 times | Only the agent has a fallback |
| 4.3 | Reply on Telegram: wrong or expired Telegram credential | Nothing catches it |
| 4.2 | Ask manager (Gmail) or Ask support team (Slack): expired login, wrong channel | Nothing catches it |
| 4.2 | Create refund and the other backend nodes: the backend can't be reached after 3 tries | Never Error only handles answers like "not found", not "no connection" |
| 4.1 | A tool can't reach the backend at all | Same as above |

In each case, the run shows **Failed** in Executions. n8n then starts 4.4, which posts in Slack: the workflow name, the node that failed, the error and a link.

Rule of thumb:
- An error the workflow handles itself (the fallback reply, a "not found" from the backend) → no 4.4
- An error that stops the workflow → 4.4

To see it, test this:
1. In 4.3, open Save ticket (Postgres) → Table → By name → `wrong_table`. Save and publish.
2. Send any message on Telegram.
3. You get a Slack message, "Workflow failed", from 4.4, and the customer gets no reply.
4. Set the table back to `support_tickets`.

This only works if 4.4 is published, and set as the Error Workflow in that workflow's settings. It also only runs for real messages (Telegram or the published chat), not when you click Execute workflow in the editor.

---

## 9. How to run Day 4

Your Day 3 setup (Pinecone, Supabase, Telegram bot) stays as it is. Do it in this order.

### Step 1: Credentials
- **Header Auth** for the backend: Name `X-API-Key`, Value: the agent key I shared
- **Gmail** (OAuth2): in n8n, Create credential → Gmail OAuth2 → Sign in with Google → Allow
- **Slack** (OAuth2): set up Slack first, see below

**Slack account and channel**
1. Go to slack.com → **Get started** → sign up with your email or Google account. Slack sends a code to your email, enter it.
2. **Create a workspace**. Name it, for example `ShopAnywhere Support`. Skip inviting people.
3. In the left sidebar, click **+ Add channels** → **Create a new channel**. Name it `support-escalations`, keep it public, click **Create**.
4. In n8n: Create credential → **Slack OAuth2 API** → **Connect my account** → pick your workspace → **Allow**.
5. Back in Slack, open `#support-escalations` and type `/invite @n8n`, so n8n can post in the channel.

Approval messages from 4.2 and error alerts from 4.4 go to this channel.

### Step 2: MCP server (4.1)
1. Import `day4_1_mcp_server.json`.
2. In all 3 tools (get_order, get_customer_orders, get_ticket), select the Header Auth credential.
3. **Publish** it.
4. Open MCP Server Trigger and copy the **Production URL**.

### Step 3: Human approval (4.2)
1. Import `day4_2_human_approval.json`.
2. Set:
   - Tell customer to wait - Telegram credential
   - Ask manager (Gmail) - Gmail credential, your email in To
   - Ask support team (Slack) - Slack credential, your channel
   - Create refund, Create return, Fix payment problem, Cancel order - Header Auth credential
3. **Publish** it.

### Step 4: Error alerts (4.4)
1. Import `day4_4_error_alerts.json`.
2. Send error alert (Slack) - Slack credential and channel.
3. **Publish** it. It still only runs when another workflow fails. Newer n8n only lists published workflows as Error Workflow.

### Step 5: Support Agent (4.3)
1. Import `day4_3_support_agent_v2.json`.
2. Credentials, same as Day 3: OpenAI (both chat models and Embeddings), Pinecone, Postgres (Chat Memory and Save ticket), Telegram (Telegram Trigger and Reply on Telegram).
3. ShopAnywhere tools (MCP Client) → Endpoint: the Production URL from Step 2.
4. request_approval → Workflow: "Day 4.2 - Human approval (sub-workflow)". Check the 7 inputs are still filled.
5. Settings (⋯ at the top) → Error Workflow → "Day 4.4 - Error alerts". Do the same in 4.1 and 4.2.
6. Unpublish your Day 3 workflow (only one workflow can use the bot), then save and **publish** 4.3.

### Step 6: Before you test
Clear the chat memory in Supabase, so old answers don't get copied:
```sql
DELETE FROM n8n_chat_histories;
```

### Step 7: Test on Telegram

The data is shared, so if someone already refunded or cancelled an order before you, you'll get a different answer. Pick another order of the same kind from `backend/README.md`.

No approval needed:

| Message | Expected |
|---|---|
| Where is my order? | Asks for the order ID |
| SA-1002 | Shipped with Delhivery, tracking number and expected date |
| Where is SA-9999? | Can't find it, asks you to check the ID |
| My email is diya.patel@example.com, what are my orders? | SA-1010, SA-1002, SA-1046 and SA-1006 |
| What's the status of ticket T-2002? | Open, about a failed payment |
| What payment methods do you accept? | From the FAQ, with Sources |
| I want to return SA-1006 | The return window is over. No approval is asked. |

With approval:

| Message | Click | Expected |
|---|---|---|
| I want a refund for SA-1001 | Approve in Gmail | Refund ID, amount and date |
| My payment for SA-1007 failed but money was taken | Approve in Slack | The money will come back |
| Please cancel SA-1003 | Approve in Slack | Cancelled, refund on its way |
| Please cancel SA-1002 | Decline in Slack | The team couldn't approve it, nothing changed |

After the refund, ask "What's the status of SA-1001?". The refund shows in the reply, so the backend database really changed.

### Step 8: Test the time limit
1. In 4.2, open Ask manager (Gmail) → Options → Limit Wait Time → set **2 Minutes**. Save and publish.
2. Ask for a refund for another order (for example SA-1020) and don't click anything.
3. After 2 minutes you get: "our team couldn't check this request in time. Nothing has been changed..."
4. Set it back to **2 Hours**.

### Step 9: Test error handling
- **Fallback reply:** in 4.3, set the OpenAI Chat Model's model to `wrong-model` (By ID), save and publish, send a message. After the retries you get "Sorry, something went wrong...". Put the model back.
- **Error alert:** follow "To see it, test this" in section 8.
