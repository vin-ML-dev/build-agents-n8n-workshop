# MCP – Model Context Protocol

## What is MCP?

MCP is a standard way to connect an AI agent to tools and data.

The name in three parts:
- **Model** - the AI model inside the agent, for example gpt-4o-mini
- **Context** - what the model needs to do its job: tools it can call (get an order, send an email) and data it can read (a file, a database)
- **Protocol** - a fixed set of rules for how the two sides talk, so any AI app and any tool can work together

So MCP = a fixed set of rules for giving a model the context it needs.

## What MCP does

MCP has two sides:
- **MCP server** - holds the tools. It tells anyone who connects: these are my tools, this is what each one does, these are the inputs it needs.
- **MCP client** - sits inside the AI app or agent. It connects to a server, gets the list of tools, and calls them when the agent needs one.

When the agent runs:
1. The client asks the server: "Which tools do you have?"
2. The server sends the list: `get_order`, `get_customer_orders`, `get_ticket`, each with a description.
3. The agent reads the customer's message and picks a tool, for example `get_order` with `SA-1002`.
4. The client sends the call to the server, the server runs the tool, and the result comes back to the agent.
5. The agent writes the answer from the result.

The model works the same way as with tools attached directly: it sees tool names and descriptions, and picks one. MCP only changes where the tools live and how they're shared.

## Example: 3 AI workflows, 3 tools

A company has 3 AI workflows: a support agent, an HR agent and a sales agent. All 3 need the same 3 tools: Orders, Gmail and Database.

![Without MCP and with MCP](mcp_without_vs_with.png)

**Without MCP**, each agent has its own copy of the tools:
- 3 agents × 3 tools = 9 tool nodes to set up
- if the Gmail tool changes, you change it in 3 places
- a new tool has to be added to every agent, one by one

**With MCP**, the tools are built once, on a shared platform: the MCP server.
- each agent has one MCP Client node that connects to the server
- if the Gmail tool changes, you change it once in the server, and all 3 agents get it
- a new tool added to the server is ready for every agent
- each agent can pick only the tools it needs, so the HR agent doesn't see the order tools

## In our project

- **4.1 MCP Server** is the shared platform. It holds `get_order`, `get_customer_orders` and `get_ticket`, and each one calls the ShopAnywhere backend.
- **ShopAnywhere tools (MCP Client)** in the support agent connects to it with the Production URL of 4.1.

Any other agent we build later, for example a returns agent, can connect to the same 4.1 server and use the same tools, without building them again.

### Never Error in the 4.1 tools

Each tool in 4.1 is an HTTP Request tool with **Options → Response → Never Error** on.

- **Off** - if the backend answers with an error code, like 404 (not found) or 403 (wrong key), n8n treats it as a failure. The tool fails, and the agent gets only a general error, so it can't tell the customer what went wrong.
- **On** - n8n doesn't fail. It gives the backend's answer to the agent as a normal result, even with a 404 or 403.

Example: the customer asks "Where is my order SA-9999?". The backend answers 404 with `{"found": false, "error": "No order found with ID SA-9999."}`.
- With Never Error, the agent reads it and replies: "We couldn't find order SA-9999. Please check the ID."
- Without it, the tool fails, and the agent gives a confused answer or the customer gets the fallback reply.

That's why the system message can say "If found = false, ask the customer to check the ID": the agent only sees `found: false` because of Never Error.

## When to use what

| Use direct tools when | Use MCP when |
|---|---|
| Only one agent needs the tool | Several agents or apps need the same tools |
| The tool is part of that agent, like its FAQ search | The tools belong to another team or system, like the order data |
| You want the simplest setup | You want to change a tool once and have every agent get it |
