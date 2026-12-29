# Day 4 – Nodes and Questions

Node settings for each workflow, and then the problems you're most likely to run into. For the concepts, see `theory.md`.

---

## 4.1 MCP Server

**MCP Server Trigger**
- Path: `shopanywhere-tools`
- Production URL appears once the workflow is active. You'll paste it in 4.3.

**The 3 tools** (HTTP Request Tool) - `get_order`, `get_customer_orders`, `get_ticket`. All read-only.
- Description: tells the AI what the tool does and when to use it
- URL: uses `$fromAI()` for the order ID, email or ticket ID
- Authentication: Header Auth (`X-API-Key`)
- Never Error: on

---

## 4.2 Human approval

In order:

- **When called by the agent** (Execute Sub-workflow Trigger) - starts the workflow with 7 inputs
- **From Telegram?** (IF) - checks if `channel` is `telegram`
- **Tell customer to wait** (Telegram) - sends "This needs a quick check by our team..."
- **Who approves?** (Switch) - `refund` and `return` go to Gmail, `payment_problem` and `cancel_order` go to Slack, anything else goes to Unknown action
- **Ask manager (Gmail)** - Send and Wait for Approval. Set To = your email, Type of Approval = Approve and Disapprove.
- **Ask support team (Slack)** - Send and Wait for Response. Authentication = OAuth2, pick your channel, Type of Approval = Approve and Disapprove.
- **Approved?** (IF) - checks `data.approved`
- **Which action?** (Switch) - one output for each action
- The 4 backend nodes (HTTP Request), all POST with `approved: true`, Header Auth, Retry On Fail and Never Error:
  - Create refund → `/api/refunds`
  - Create return → `/api/returns`
  - Fix payment problem → `/api/orders/{order_id}/fix-payment`
  - Cancel order → `/api/orders/{order_id}/cancel`
- **Approved result**, **Declined result**, **Unknown action** (Edit Fields) - what goes back to the agent: `approved` and `result`

---

## 4.3 Support Agent v2

Same as Day 3, with these changes:

- **ShopAnywhere tools (MCP Client)** - Endpoint = Production URL from 4.1, Server Transport = HTTP Streamable
- **request_approval** (Call n8n Workflow Tool) - Workflow = Day 4.2. `action`, `order_id`, `reason` come from `$fromAI()`, the rest from Customer message.
- **Support Agent** - new system message, and On Error = Continue (using error output)
- **OpenAI Chat Model** and **OpenAI Chat Model (helpers)** - Retry On Fail, 3 tries, 2 seconds apart
- **Final reply** / **Fallback reply** (Edit Fields) - hold the message in `reply`, both go to Which channel?

---

## 4.4 Error alerts

- **Error Trigger** - runs when a workflow that has this set as its Error Workflow fails
- **Send error alert (Slack)** - posts the workflow name, the node that failed, the error and a link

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

**Nothing came in Slack.**
Check the channel in the Slack node, and run `/invite @n8n` in that channel.

**request_approval says "Workflow not found".**
Workflow IDs are different in every n8n account. Select Day 4.2 again in the Workflow field and check the 7 inputs are still there.

**The agent promised a refund without asking anyone.**
Check the system message wasn't edited and that request_approval is connected to the agent.

**Can I change who approves what?**
Yes, in the Who approves? Switch in 4.2. If you don't use Slack, you can send everything to Gmail.

**I broke the model and got the fallback reply, but no alert in Slack.**
That's expected. The fallback handled the error, so the run didn't fail. See section 8 in theory.

**No alert even when the workflow really fails.**
Make sure 4.4 is set as the Error Workflow in 4.3's settings, and 4.3 is active.

**The Telegram bot stopped replying.**
Only one active workflow can use the bot. Deactivate the Day 3 workflow and activate 4.3.

**Do I still need the Day 3 setup?**
Yes. 4.3 still uses Pinecone for the FAQ, Postgres for memory and tickets, and your Telegram bot.
