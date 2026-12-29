# Refund, step by step – every node that runs

A customer on Telegram asks for a refund, and the manager approves it on Gmail. This follows the message through every node that runs, what each one gets, what it does, and what it passes on.

The order (after a data reset):

| order_id | customer | item | amount | status | payment_status |
|---|---|---|---|---|---|
| SA-1020 | Saanvi Shah (C-014) | Winter jacket | Rs. 2,799 | Delivered | Paid |

The customer sends: **"I want a refund for SA-1020"**

---

## Part 1: The message comes in (4.3)

**1. Telegram Trigger** · `Telegram Trigger`
- Gets the message from the bot.
- Output: the full Telegram message, with `message.text = "I want a refund for SA-1020"` and `message.chat.id = 9223806545`.

**2. Customer message** · `Edit Fields (Set)`
- Puts the message in the same shape for both channels.
- Output:
  ```json
  { "chatInput": "I want a refund for SA-1020", "channel": "telegram",
    "sessionId": "telegram-9223806545", "telegramChatId": "9223806545" }
  ```

**3. Support Agent** · `AI Agent`
- Gets `chatInput`, the system message and its tools. It decides what to do, step by step.

**4. Postgres Chat Memory** · `Postgres Chat Memory`
- Loads the last 10 messages of `telegram-9223806545` from Supabase, so the agent knows what was said before.

**5. OpenAI Chat Model** · `OpenAI Chat Model`
- The agent's brain. It reads the message and the system message: "Changes: first check the order with get_order, then call request_approval".
- Decision: call `get_order` with `SA-1020`.

---

## Part 2: The agent checks the order (4.1, read only)

**6. ShopAnywhere tools (MCP Client)** · `MCP Client Tool`
- Sends the tool call to the 4.1 MCP server.

**7. MCP Server Trigger** (4.1) · `MCP Server Trigger`
- Receives the call and runs the `get_order` tool.

**8. get_order** (4.1) · `HTTP Request Tool`
- Calls the backend: `GET /api/orders/SA-1020`, with the agent key.
- The backend answers with the order: Winter jacket, Rs. 2,799, Delivered, Paid, the customer, `can_return: true`.
- Nothing changes in the database. It's only a read.

The result goes back to the agent through the MCP client.

**9. OpenAI Chat Model** (again)
- The order exists and is paid, so a refund is possible.
- Decision: call `request_approval` with:
  - `action` = `refund`
  - `order_id` = `SA-1020`
  - `reason` = "Customer requested a refund for the Winter jacket order."

---

## Part 3: Asking a person (4.2)

**10. request_approval** (4.3) · `Call n8n Workflow Tool`
- Starts 4.2 with 7 inputs: the 3 from the AI, plus `customer_message`, `session_id`, `channel` and `telegram_chat_id` from Customer message.
- The agent's run now waits for 4.2 to finish.

**11. When called by the agent** (4.2) · `Execute Workflow Trigger`
- Receives the 7 inputs.

**12. From Telegram?** · `If`
- `channel` is `telegram` → true.

**13. Tell customer to wait** · `Telegram` (Send a text message)
- The customer gets: "This needs a quick check by our team. I'll reply here once they decide."

**14. Who approves?** · `Switch`
- `action` is `refund` → output Manager (Gmail).

**15. Ask manager (Gmail)** · `Gmail` (Send message and wait for response)
- Sends the email:
  ```
  Subject: Approval needed: refund for SA-1020
  Action: refund
  Order: SA-1020
  Why: Customer requested a refund for the Winter jacket order.
  Customer said: I want a refund for SA-1020
  Conversation: telegram-9223806545
  [Approve] [Decline]
  ```
- The workflow stops here and waits. In n8n, the execution shows as **Waiting**.

The manager reads the email and clicks **Approve**.

- Output: `{ "data": { "approved": true } }`

**16. Approved?** · `If`
- `data.approved` is `true` → true.

**17. Which action?** · `Switch`
- `action` is `refund` → output refund.

---

## Part 4: The change in the backend

**18. Create refund** · `HTTP Request`
- Calls the backend: `POST /api/refunds` with:
  ```json
  { "order_id": "SA-1020", "reason": "Customer requested a refund for the Winter jacket order.", "approved": "true" }
  ```

The backend checks its rules:
- is `approved` true? Yes
- does SA-1020 exist? Yes
- is it `Paid`? Yes

Then it changes the database:

| Table | Before | After |
|---|---|---|
| refunds | 12 rows, last RF-4012 | new row **RF-4013**: SA-1020, Rs. 2,799, Processing, expected in 7 days |
| orders (SA-1020) | payment_status = Paid | payment_status = **Refunded** |

The order status stays Delivered. The backend answers:
```json
{ "ok": true, "refund_id": "RF-4013",
  "message": "Refund RF-4013 of Rs. 2,799 has been approved. It should reach the original payment method by <today + 7 days>." }
```

**19. Approved result** · `Edit Fields (Set)`
- Keeps only what the agent needs:
  ```json
  { "approved": true, "result": "Refund RF-4013 of Rs. 2,799 has been approved. It should reach the original payment method by ..." }
  ```
- This is the last node of 4.2, so this goes back to request_approval.

---

## Part 5: The reply (back in 4.3)

**20. Support Agent** (resumed)
- The agent's run continues. n8n passes the tool's result on as the agent's output, without the agent writing a new reply. So the output is `approved` and `result`, not a sentence for the customer.

**21. Format reply (Basic LLM Chain)** · `Basic LLM Chain`
- There's no agent reply, but there is a team decision, so it writes a short, friendly answer from `result`.
- Uses **OpenAI Chat Model (helpers)** and **Structured Output Parser**.
- Output:
  ```json
  { "answer": "Good news! Your refund RF-4013 of Rs. 2,799 has been approved. It should reach your original payment method by ...", "sources": [] }
  ```

**22. Classify category (Text Classifier)** · `Text Classifier`
- Reads "I want a refund for SA-1020" → `returns_refunds`. Uses the helpers model.

**23. Build ticket** · `Edit Fields (Set)`
- Puts the row together: session_id, channel, customer_message, answer, sources, category.

**24. Save ticket (Postgres)** · `Postgres` (Insert)
- Adds a row to `support_tickets` in Supabase.

**25. Final reply** · `Edit Fields (Set)`
- `reply` = the answer from Build ticket.

**26. Which channel?** · `If`
- `channel` is `telegram` → true.

**27. Reply on Telegram** · `Telegram` (Send a text message)
- The customer gets: "Good news! Your refund RF-4013 of Rs. 2,799 has been approved. It should reach your original payment method by ..."

---

## What changed, in the end

| Where | Change |
|---|---|
| Backend: refunds | New refund RF-4013 for SA-1020, Rs. 2,799, Processing |
| Backend: orders | SA-1020 payment_status: Paid → Refunded |
| Supabase: support_tickets | 1 new row, category returns_refunds |
| Supabase: n8n_chat_histories | The customer's message and the reply, for the next message |
| Customer's Telegram | 2 messages: "This needs a quick check..." and the refund confirmation |

## If the manager clicks Decline

Steps 1 to 15 are the same. Then:
- **16. Approved?** → false
- **Declined result** (`Edit Fields (Set)`) → `approved: false`, `result`: "Our team reviewed this request and could not approve it. Nothing has been changed..."
- Steps 18 and 19 don't run. **The backend is not called, nothing changes in the database.**
- Steps 20 to 27 run as above, and the customer gets: "Sorry, our team couldn't approve this request. Nothing has been changed..."

## If the refund is asked for again

The customer asks for a refund for SA-1020 again, and the manager clicks Approve. In step 18, the backend sees that `payment_status` is already `Refunded`, so it refuses:
```json
{ "ok": false, "error": "Order SA-1020 can't be refunded: its payment status is Refunded." }
```
Approved result then sends `approved: true` with this error as `result`, and the customer is told it can't be refunded again. The database doesn't change.
