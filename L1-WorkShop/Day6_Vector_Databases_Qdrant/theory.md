# Day 2 – Vector Databases with Pinecone

**Hands-on project:** ShopAnywhere Knowledge Base. Load the company's FAQ and policies into Pinecone with an automatic ingestion workflow.

**Learning outcome:** Build a permanent, searchable knowledge base that your AI agent can use.

---

## 1. What is a vector database?

On Day 1, the Simple Vector Store lost everything when n8n restarted. A **vector database** is a real database. It **saves vectors permanently** and finds similar ones very fast, even among millions.

### How is it different from SQL or Google Sheets?

| | Google Sheets | SQL database (PostgreSQL) | Vector database (Pinecone) |
|---|---|---|---|
| **Stores** | Rows and columns | Tables of rows | Vectors, plus the text and labels saved with them |
| **Example search** | "Show row 42" | "Orders where status = Shipped" | "Find the 4 chunks most similar in meaning to this question" |
| **How it matches** | Exact values | Exact values and ranges | **Similar meaning** |
| **Good for** | Small lists | Orders, customers, tickets, chat history | Knowledge for RAG |

**Simple rule:**
- Searching by **exact values**? Use SQL.
- Searching by **meaning**? Use a vector database.

The final project uses both: **Pinecone** for knowledge, and **PostgreSQL** for memory and tickets.

---

## 2. Pinecone basics: index, records, vectors and metadata

**Pinecone** is a vector database that runs in the cloud. It has a free plan called **Starter**.

| Pinecone word | What it means | Like in SQL | In our project |
|---|---|---|---|
| **Index** | A named place that holds your vectors | A table | `shopanywhere-kb` |
| **Record** | One saved item | A row | One chunk of a document |
| **Vector** | The numbers that show the chunk's meaning | – | 1,536 numbers from OpenAI |
| **Metadata** | Extra data saved with the record | Other columns | The chunk text, plus labels like `source` and `file_id` |

Every index has two settings that you choose once, when you create it:

- **Dimension:** how many numbers each vector has. It **must match** your embedding model.
- **Metric:** how Pinecone measures similarity. We use **cosine**, the usual choice for text.

This is what one record looks like in Pinecone:

```json
{
  "id": "a1b2-...",
  "values": [0.012, -0.044, ... 1536 numbers],
  "metadata": {
    "text": "Most items can be returned within 30 days of delivery...",
    "source": "return_policy.pdf",
    "file_id": "1AbC...",
    "category": "returns_refunds",
    "updated_at": "2026-12-19T10:00:00+05:30"
  }
}
```

The chunk's text is saved in the metadata, in a field called `text`.

---

## 3. Choosing your embedding model

Today you only need an **embedding model**. There is no chat model yet.

| Provider | Embedding model | Dimension |
|---|---|---|
| **OpenAI** (used in the workflow file) | `text-embedding-3-small` | **1536** |
| **Google Gemini** | `gemini-embedding-001` | **3072** |

Groq has no embedding models. If you use Groq for chat later, use OpenAI or Gemini here.

> **Important rules:**
> 1. The index's **dimension must match** your embedding model.
> 2. Use the **same embedding model** for saving and for searching, today and on every later day.
> 3. If you change the embedding model, **delete the index** and run the ingestion again.

---

## 4. Setting up Pinecone (free Starter plan)

1. Go to **app.pinecone.io** and sign up. Google login works.
2. Stay on the free **Starter** plan. You don't need to add a card.
3. In the menu on the left, open **API Keys**. Create a key and copy it. Save it somewhere safe.

That's all. **You don't need to create the index yourself.** The workflow creates it for you the first time it runs.

> ⚠️ **Keep your API key secret.** Don't share it in chats, screenshots or on GitHub.

**Starter plan limits:** up to 5 indexes and 2 GB of storage, in one region (AWS `us-east-1`). That is much more than you need for this workshop.

---

## 5. Pinecone in n8n

n8n has a built-in **Pinecone Vector Store** node. It does the RAG work: **saving** documents and **searching** them.

For three other jobs, the workflow uses **HTTP Request** nodes. These send requests straight to Pinecone:

| HTTP node | What it does |
|---|---|
| **Create index (if missing)** | Creates the `shopanywhere-kb` index. If it already exists, the workflow just continues. |
| **Get index host** | Gets your index's own web address (its **host**). Every index has one. |
| **Delete old chunks of this file** | Deletes the old chunks of a file before saving the new ones. |

All three use your Pinecone API key, saved in a **Header Auth** credential.

---

## 6. The ingestion workflow: Google Drive → Split → Embed → Pinecone

**Ingestion** means putting documents into the knowledge base. It is Part 1 of RAG from Day 1, but now it is automatic and permanent.

```
Run ingestion
  → Create index (if missing)
  → Wait for index                      (a new index needs a few seconds to get ready)
  → Get index host
  → Find files in ShopAnywhere folder   (Google Drive: one item per file)
  → Delete old chunks of this file      (Pinecone: remove the old version)
  → Download file                       (Google Drive: get the PDF)
  → Pinecone Vector Store (insert)
        ├─ Embeddings OpenAI
        └─ Default Data Loader (adds metadata) ◄─ Recursive Character Text Splitter
```

n8n runs each step **once for each file**. So if the folder has 3 PDFs, all 3 go through the workflow automatically.

In today's workflow, **Part 1 (ingestion)** is on the left and **Part 2 (test search)** is on the right.

---

## 7. Adding metadata to documents

**Metadata** means labels saved with each chunk. It doesn't change the vector, but it is very useful:

| Metadata | Example value | Why it's useful |
|---|---|---|
| `source` | `return_policy.pdf` (the file name) | The agent can **show where the answer came from** |
| `file_id` | The Google Drive file ID | Lets us **find and delete** all chunks of one file when it changes |
| `category` | `returns_refunds`, `shipping` or `general_faq` (based on the file name) | Lets you search only one topic |
| `updated_at` | The date and time of ingestion | Shows how up to date the knowledge is |

You add metadata in **Default Data Loader → Options → Metadata**.

---

## 8. Similarity search: top results and scores

When you search, Pinecone compares the question's vector with the saved vectors. It returns the **top K** closest records, each with a **similarity score**.

- With cosine, a **higher score means more similar**. For text, scores are usually between 0 and 1.
- Compare scores with each other. A relevant chunk scores clearly higher than unrelated ones. There is no single "good" number.
- **Top K** (called **Limit** in n8n) is how many results come back. Too few can miss information. Too many add unrelated text and cost more. Start with **4**.

**Part 2** of today's workflow is a search tester. Open the chat, ask a question and see the 4 best chunks with their scores and sources. No chat model is used here, only search. Use it to check your knowledge base **before** you build the agent on Day 3.

---

## 9. Keeping the knowledge base up to date

**The problem:** if you run the ingestion twice, every chunk is saved **twice**. Then search returns the same chunk twice. And if a policy changed, the old and the new versions both appear, so the agent might give the old rule.

**Our solution: delete, then insert, for each file.**

1. Every chunk saves its `file_id` in its metadata.
2. Before saving a file, delete all records with that file's `file_id`.
3. Save the new chunks.

Now you can run the ingestion as often as you like. Each file always has exactly one up-to-date set of chunks.

**Running it automatically (optional):** replace **Run ingestion** with a **Schedule Trigger** (for example, every night) or a **Google Drive Trigger** (when a file is created or updated).

**When you delete a document from Drive,** also delete its records from Pinecone. Otherwise the agent still knows its old content.

---

## 10. n8n nodes you'll use

### Manual Trigger (`Run ingestion`)
- Starts Part 1 when you click **Execute workflow**.

### HTTP Request
- Sends a request straight to Pinecone. Used for three steps: create the index, get its host and delete old chunks.
- **Credential:** **Header Auth**, with name `Api-Key` and your Pinecone API key as the value.
- **Create index** and **Delete old chunks** have **On Error** set to **Continue**. So a message like "index already exists" doesn't stop the workflow.

### Wait (`Wait for index`)
- Waits 10 seconds. A brand-new index needs a few seconds before it can save data.

### Google Drive
- Works with files in your Google Drive. Used twice:
  - **Find files in ShopAnywhere folder:** lists every file in your folder. Paste your **folder ID** in **Filter → Folder**. The folder ID is the last part of the folder's web address.
  - **Download file:** downloads each file so it can be read.
- **Credential:** Google Drive OAuth2 (sign in with your Google account).
- **Tip:** use PDF or text files. Google Docs need to be converted first (in **Download → Options → Google File Conversion**).

### Default Data Loader
- Same as Day 1: it reads the PDF and gets its text (Type of Data = **Binary**).
- New today: it adds **four metadata fields** (`source`, `file_id`, `category`, `updated_at`).

### Recursive Character Text Splitter
- Same as Day 1: Chunk Size **800**, Chunk Overlap **100**.

### Embeddings OpenAI
- Turns text into vectors, like on Day 1.
- Used twice: once to save the chunks and once to search. Both must use the **same model**.
- Model: `text-embedding-3-small`. If you use Gemini, choose **Embeddings Google Gemini** with `gemini-embedding-001`.

### Pinecone Vector Store
- Connects RAG to Pinecone. Used in two modes today:
  - **Insert Documents** (Part 1): saves the chunks and their vectors.
  - **Get Many** (Part 2): takes the question and returns the top chunks with their scores. **Limit** = 4.
- On Day 3 you will use a third mode, **Retrieve Documents (As Tool for AI Agent)**.
- **Pinecone Index:** `shopanywhere-kb`
- **Credential:** **Pinecone API** (your API key).

### Chat Trigger (`Test search (chat)`)
- Starts Part 2 when you send a message in **Open chat**.

### Code (`Show results with scores`)
- Turns the search results into easy-to-read text for the chat, showing each score and source.

---

## 11. Hands-on project: ShopAnywhere Knowledge Base

1. Create a new Google Drive folder, for example `ShopAnywhere KB`. Upload the three PDFs from the `sample_docs` folder: FAQ, return policy and shipping policy. Copy the **folder ID** from the folder's web address.
2. In n8n, import `day2_knowledge_base_ingestion.json`.
3. Create these credentials and select them in the matching nodes:
   - **Google Drive OAuth2:** both Google Drive nodes
   - **OpenAI:** both Embeddings OpenAI nodes
   - **Pinecone API** (your API key): both Pinecone Vector Store nodes
   - **Header Auth** (name `Api-Key`, value = your Pinecone API key): all three HTTP Request nodes
4. In **Find files in ShopAnywhere folder**, paste your folder ID.
5. **Using Gemini instead of OpenAI?** Swap both embeddings nodes for **Embeddings Google Gemini** (`gemini-embedding-001`). Then, in **Create index (if missing)**, change `"dimension": 1536` to `"dimension": 3072`.
6. Click **Execute workflow**. Then open **app.pinecone.io**: the index `shopanywhere-kb` should now have records. Open it and look at one record's metadata.
7. Run the workflow again. The number of records should stay **the same**, because there are no duplicates. Pinecone can take a few seconds to update the count.
8. Click **Open chat** and try these searches:

| Search | What you should see |
|---|---|
| How long do refunds take? | Top result from `return_policy.pdf` |
| Is express delivery available in my village? | A result from `shipping_policy.pdf` (express delivery is for metro cities only) |
| Do you sell cars? | **Lower** scores, because nothing really matches |

### If something goes wrong

| Problem | Fix |
|---|---|
| "Index not found" on the very first run | The new index wasn't ready yet. Click **Execute workflow** again. |
| An error about the vector **dimension** | The index was made for a different embedding model. Delete `shopanywhere-kb` at app.pinecone.io and run the workflow again. |
| An error about a **document schema** | The index was created in the Pinecone website with the wrong type. Delete it and let the workflow create it. |
| 401 or "unauthorized" error | Check the API key in both credentials. The Header Auth name must be exactly `Api-Key`. |
