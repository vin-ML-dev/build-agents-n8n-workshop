# Day 4 – Nodes and Questions

Node settings for each workflow, and then the problems you're most likely to run into. For the concepts, see `theory.md`.

---

## 4.1 MCP Server

Each node: its name in the workflow, the n8n node to search for when you add it, what it's for, and its settings.

**MCP Server Trigger** · n8n node: `MCP Server Trigger`
- Use: turns this workflow into an MCP server, so any agent with an MCP client can use its tools
- Path: `shopanywhere-tools`
- The Production URL appears once the workflow is published. You'll paste it in 4.3.

**get_order**, **get_customer_orders**, **get_ticket** · n8n node: `HTTP Request Tool`
- Use: the 3 tools the server offers. Each one reads data from the backend. None of them change anything.
- Description: tells the AI what the tool does and when to use it
- URL: uses `$fromAI()` for the order ID, email or ticket ID
- Authentication: Header Auth (`X-API-Key`)
- Never Error: on, so a "not found" answer reaches the agent instead of failing the tool

---

## 4.2 Human approval

In order:

**When called by the agent** · n8n node: `Execute Workflow Trigger` (When Executed by Another Workflow)
- Use: starts this workflow when the agent's request_approval tool calls it
- Inputs: action, order_id, reason, customer_message, session_id, channel, telegram_chat_id

**From Telegram?** · n8n node: `If`
- Use: checks if `channel` is `telegram`, so only Telegram customers get the wait message

**Tell customer to wait** · n8n node: `Telegram` (Send a text message)
- Use: sends "This needs a quick check by our team..." while the person decides

**Who approves?** · n8n node: `Switch`
- Use: picks who decides. `refund` and `return` go to Gmail, `payment_problem` and `cancel_order` go to Slack, anything else goes to Unknown action.

**Ask manager (Gmail)** · n8n node: `Gmail` (Send message and wait for response)
- Use: emails the manager with Approve and Decline buttons, and waits for the click
- To: your email. Response Type: Approval. Type of Approval: Approve and Disapprove.

**Ask support team (Slack)** · n8n node: `Slack` (Send message and wait for response)
- Use: posts in the Slack channel with Approve and Decline buttons, and waits for the click
- Authentication: OAuth2. Pick your channel. Type of Approval: Approve and Disapprove.

**Approved?** · n8n node: `If`
- Use: checks `data.approved`. Approved goes to Which action?, declined goes to Declined result.

**Which action?** · n8n node: `Switch`
- Use: one output for each action, so the right backend call runs

**Create refund**, **Create return**, **Fix payment problem**, **Cancel order** · n8n node: `HTTP Request`
- Use: make the change in the backend, only after approval
- All POST with `approved: true`, Header Auth, Retry On Fail and Never Error:
  - Create refund → `/api/refunds`
  - Create return → `/api/returns`
  - Fix payment problem → `/api/orders/{order_id}/fix-payment`
  - Cancel order → `/api/orders/{order_id}/cancel`

**Approved result**, **Declined result**, **Unknown action** · n8n node: `Edit Fields (Set)`
- Use: what goes back to the agent: `approved` (true or false) and `result` (what happened)

---

## 4.3 Support Agent v2

New in Day 4: ShopAnywhere tools (MCP Client), request_approval, Fallback reply, Final reply, Tell team agent failed. The rest is from Day 3, with the changes listed.

**When chat message received** · n8n node: `Chat Trigger`
- Use: receives messages from the website chat

**Telegram Trigger** · n8n node: `Telegram Trigger`
- Use: receives messages from your Telegram bot. Updates: message.

**Customer message** · n8n node: `Edit Fields (Set)`
- Use: puts both channels in the same shape: `chatInput`, `channel`, `sessionId`, `telegramChatId`

**Support Agent** · n8n node: `AI Agent`
- Use: reads the message, picks tools and writes the answer
- New system message. On Error: Continue (using error output), so a failure goes to Fallback reply.

**OpenAI Chat Model** · n8n node: `OpenAI Chat Model`
- Use: the model the agent thinks with
- Retry On Fail: 3 tries, 2 seconds apart

**Postgres Chat Memory** · n8n node: `Postgres Chat Memory`
- Use: keeps the last 10 messages of each chat, so follow-up questions make sense
- Session ID: `sessionId` from Customer message

**Pinecone Vector Store (knowledge base)** · n8n node: `Pinecone Vector Store` (Retrieve Documents (As Tool for AI Agent))
- Use: the `faq_documents` tool. Searches the FAQ in Pinecone.
- Index `shopanywhere-kb-legacy`, namespace `shopanywhere`

**Embeddings OpenAI** · n8n node: `Embeddings OpenAI`
- Use: turns the question into numbers, so Pinecone can find similar chunks

**ShopAnywhere tools (MCP Client)** · n8n node: `MCP Client Tool`
- Use: connects the agent to the 4.1 MCP server and gives it get_order, get_customer_orders and get_ticket
- Endpoint: Production URL from 4.1. Server Transport: HTTP Streamable.

**request_approval** · n8n node: `Call n8n Workflow Tool`
- Use: the only way to change anything. Runs 4.2 and waits for its result.
- Workflow: Day 4.2. `action`, `order_id`, `reason` come from `$fromAI()`, the rest from Customer message.

**Format reply (Basic LLM Chain)** · n8n node: `Basic LLM Chain`
- Use: normally tidies up the agent's reply into `answer` and `sources`. After an approval, it drafts the reply from `approved` and `result`, because the resumed agent doesn't write one.

**Structured Output Parser** · n8n node: `Structured Output Parser`
- Use: makes Format reply return JSON with `answer` and `sources`

**OpenAI Chat Model (helpers)** · n8n node: `OpenAI Chat Model`
- Use: the model for Format reply and Classify category
- Retry On Fail: 3 tries, 2 seconds apart

**Classify category (Text Classifier)** · n8n node: `Text Classifier`
- Use: puts each message in a category: orders_delivery, payments, returns_refunds, products, account, general, other

**Build ticket** · n8n node: `Edit Fields (Set)`
- Use: puts together the ticket row: session, channel, message, answer, sources, category

**Save ticket (Postgres)** · n8n node: `Postgres` (Insert)
- Use: saves the ticket in the `support_tickets` table in Supabase

**Final reply** / **Fallback reply** · n8n node: `Edit Fields (Set)`
- Use: hold the message in `reply`. Final reply has the agent's answer, Fallback reply has "Sorry, something went wrong...". Both go to Which channel?

**Tell team agent failed (Slack)** · n8n node: `Slack` (Send a message)
- Use: on the agent's error output, tells the team the agent failed. Posts the error, the customer message and the execution ID.
- Select your Slack credential and channel. On Error: Continue, so a Slack problem never stops the reply.

**Which channel?** · n8n node: `If`
- Use: sends the reply back where the message came from

**Reply on Telegram** · n8n node: `Telegram` (Send a text message)
- Use: sends the reply to the customer's Telegram chat

**Reply in website chat** · n8n node: `Edit Fields (Set)`
- Use: puts the reply in `output`, which the website chat shows

---

## 4.4 Error alerts

**Error Trigger** · n8n node: `Error Trigger`
- Use: runs when a workflow that has 4.4 as its Error Workflow fails

**Send error alert (Slack)** · n8n node: `Slack` (Send a message)
- Use: posts the workflow name, the node that failed, the error and a link to the execution

---

## Questions

**Which orders should I test with?**
`backend/README.md` has the demo orders (SA-1001 to SA-1010) and more orders for each case.

**SA-1001 says it's already refunded, but I didn't do it.**
Someone else in class did. The data is shared. Pick another order of the same kind from `backend/README.md`. I reset the data before each session.

**Can I check the backend data myself?**
You can read it with curl and the agent key:
```bash
curl -H "X-API-Key: AGENT-KEY" https://YOUR-BACKEND-ADDRESS/api/orders/SA-1001
```
You can't add, edit or delete records. That needs the admin key.

**I'm getting "Missing or wrong X-API-Key".**
Check your Header Auth credential. Name should be `X-API-Key` and the value should be the agent key, with no spaces before or after it.

**The backend address isn't opening.**
Message me. It probably needs a reload on my side.

**Test URL or Production URL for the MCP Client?**
Production. The Test URL only works while you're testing in the editor.

**The MCP Client shows an error.**
4.1 has to be active, and you need the Production URL.

**The agent isn't getting order details.**
Check that `YOUR-BACKEND-ADDRESS` is replaced in all 3 tools and the credential is selected in each.

**Why does even a simple cancel need approval?**
That's our rule for this agent: it only reads data and writes replies. Any change, big or small, needs a person. The backend also refuses changes without an approval, so the agent can't skip it.

**Can the agent open a ticket?**
No, that would be a change too. Every conversation is already saved as a ticket in Postgres by the Save ticket node (from Day 3).

**The execution is stuck on "Waiting".**
It's not stuck, it's waiting for someone to click Approve or Decline.

**I didn't get the approval email.**
Check the To field in the Gmail node, and your spam folder.

**Got "Address not found" from Mail Delivery Subsystem.**
The To field in Ask manager (Gmail) still has a placeholder address. Put your own email there, save and publish 4.2.

**Nothing came in Slack.**
Check the channel in the Slack node, and run `/invite @n8n` in that channel.

**request_approval says "Workflow not found".**
Workflow IDs are different in every n8n account. Select Day 4.2 again in the Workflow field and check the 7 inputs are still there.

**After an approval, the customer got "You must format your output as a JSON value..."**
That's the old Format reply prompt. After an approval, the resumed agent passes on only `approved` and `result`, with no reply text, so the old prompt had nothing to format. Use the Format reply prompt from the current 4.3 file, which drafts the reply from the result.

**The agent approved a refund or return without asking anyone.**
Open the run in Executions. If request_approval isn't under Support Agent, the agent decided by itself. Check that the system message wasn't edited, that request_approval is connected to the agent, and that Reasoning Effort on the agent's OpenAI Chat Model is Medium. On Low it sometimes skips the tool. Then clear its memory and try again.

**Can I change who approves what?**
Yes, in the Who approves? Switch in 4.2. If you don't use Slack, you can send everything to Gmail.

**I broke the model and got the fallback reply, but no alert in Slack.**
Check Tell team agent failed (Slack) in 4.3 has your credential and channel, and that you published 4.3. This alert comes from 4.3 itself, not from 4.4, because the fallback handled the error and the run didn't fail.

**No alert even when the workflow really fails.**
Make sure 4.4 is published and set as the Error Workflow in 4.3's settings, and 4.3 is active.

**4.4 doesn't show up in the Error Workflow list.**
Publish 4.4 first. Newer n8n versions only list published workflows there.

**The Telegram bot stopped replying.**
Only one active workflow can use the bot. Deactivate the Day 3 workflow and activate 4.3.

**Do I still need the Day 3 setup?**
Yes. 4.3 still uses Pinecone for the FAQ, Postgres for memory and tickets, and your Telegram bot.
