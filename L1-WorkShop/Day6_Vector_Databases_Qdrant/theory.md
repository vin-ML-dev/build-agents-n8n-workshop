# Day 2 – Vector Databases with Qdrant
### Building the company knowledge base

**Hands-on project:** ShopAnywhere Knowledge Base – load the company's policies and FAQs into Qdrant with an automated ingestion workflow.
**Workflow file:** `day2_knowledge_base_ingestion.json`
**Sample documents:** `../sample_docs/` (FAQ, return policy, shipping policy) – upload all three to one Google Drive folder.

**By the end of today you will:** have a permanent, searchable knowledge base that your AI agent can use.

---

## 1. What is a vector database, and how is it different from SQL or Google Sheets?

Yesterday's Simple Vector Store forgot everything when n8n restarted. A **vector database** is a real database built to **store vectors permanently and find similar ones very fast**, even among millions.

| | Google Sheets | SQL database (PostgreSQL) | Vector database (Qdrant) |
|---|---|---|---|
| Stores | Rows and columns | Tables of rows | Vectors + the text and labels attached to them |
| Typical question | "Show row 42" | "Orders where status = 'Shipped'" | "Find the 4 chunks **most similar in meaning** to this question" |
| Matching | Exact values | Exact values, ranges | **Closeness of meaning** (similarity) |
| Good for | Small lists, manual work | Orders, customers, tickets, chat history | Knowledge for RAG |

**Simple rule:** if you search by *exact values*, use SQL. If you search by *meaning*, use a vector database. Our final project uses **both**: Qdrant for knowledge, PostgreSQL for memory and tickets.

---

## 2. Introduction to Qdrant: collections, points, vectors and payload

Qdrant (say "quadrant") is an open-source vector database with a free cloud tier.

| Qdrant word | Simple meaning | SQL comparison | In our project |
|---|---|---|---|
| **Collection** | A named container for one kind of data | A table | `shopanywhere_kb` |
| **Point** | One stored item | A row | One chunk of a document |
| **Vector** | The numbers that represent the chunk's meaning | – | 3,072 numbers from Gemini |
| **Payload** | Extra data attached to the point (JSON) | Other columns | The chunk text + metadata (`source`, `category`, `file_id`, `updated_at`) |

A collection also has two fixed settings:
- **Vector size** – how many numbers each vector has. It **must match** your embedding model (`gemini-embedding-001` → 3072).
- **Distance** – how closeness is measured. We use **Cosine** (compares the *direction* of vectors – the standard choice for text).

How n8n saves a point in Qdrant:
```json
{
  "id": "a1b2-...",
  "vector": [0.012, -0.044, ... 3072 numbers],
  "payload": {
    "content": "Most items can be returned within 30 days of delivery...",
    "metadata": {
      "source": "return_policy.pdf",
      "file_id": "1AbC...",
      "category": "returns_refunds",
      "updated_at": "2026-12-19T10:00:00+05:30"
    }
  }
}
```

---

## 3. Setting up Qdrant Cloud (free tier)

1. Go to **cloud.qdrant.io** and sign up (Google login works).
2. **Create a cluster** → choose the **Free** tier and a region close to you.
3. When it's ready, copy the **Cluster URL** (looks like `https://xxxx.region.cloud.qdrant.io:6333`).
4. Create an **API key** for the cluster and copy it once. Store it safely: never paste it in chat, screenshots or GitHub.
5. Open the cluster's **Dashboard** – later you'll see your collection and points here.
6. In n8n, create a **Qdrant API** credential: URL = cluster URL, API key = your key.

> Free clusters can be paused after a period of no use. If n8n can't connect, open the Qdrant console and resume the cluster.

---

## 4. Installing Qdrant's official n8n node

There are **two different Qdrant nodes** in n8n. Don't mix them up:

| Node | Comes with | Used for |
|---|---|---|
| **Qdrant Vector Store** | Built into n8n (AI / LangChain nodes) | The RAG work: insert documents, search, act as an agent tool |
| **Qdrant** (official node by Qdrant) | Installed separately (`@qdrant/n8n-nodes-qdrant`) | **Managing** the database: create/delete collections, count points, delete points by filter, create payload indexes, raw search and more |

**How to install:**
- **n8n Cloud:** open the nodes panel (+), search **Qdrant**, choose the one from Qdrant and click **Install** (verified community node; an owner/admin may need to allow it).
- **Self-hosted:** **Settings → Community nodes → Install** → package name `@qdrant/n8n-nodes-qdrant`.
- After installing, it uses its own Qdrant credential (same URL + API key).

**Note about the JSON file:** so that the file imports cleanly even before the community node is installed, the three management steps (create collection, create index, delete old chunks) are done with **HTTP Request** nodes calling Qdrant's REST API. These call **exactly the same operations** the official node performs. In class, install the official node and swap each HTTP node for it:

| HTTP node in the file | Equivalent official Qdrant node operation |
|---|---|
| Create collection (if missing) | Collection → Create |
| Index metadata.file_id | Payload index → Create |
| Delete old chunks of this file | Point → Delete (with a filter) |

---

## 5. Building a document ingestion workflow: Google Drive → Split → Embed → Qdrant

**Ingestion** = the process of taking documents and putting them into the knowledge base (Phase 1 of RAG from Day 1, now automated and permanent).

```
Run ingestion
  → Create collection (if missing)
  → Index metadata.file_id
  → Find files in ShopAnywhere folder   (Google Drive: one item per file)
  → Delete old chunks of this file      (Qdrant: remove the previous version)
  → Download file                       (Google Drive: get the PDF)
  → Qdrant Vector Store (insert)
        ├─ Embeddings Google Gemini
        └─ Default Data Loader (adds metadata) ◄─ Recursive Character Text Splitter
```

n8n runs each step **once per file**, so 3 PDFs flow through as 3 items automatically.

---

## 6. Adding metadata (source, category, date) to documents

**Metadata** = labels stored with each chunk. It doesn't change the vector, but it is very useful:

| Metadata | Value in our workflow | Why it's useful |
|---|---|---|
| `source` | File name, e.g. `return_policy.pdf` | The agent can **show sources** ("Sources: return_policy.pdf") |
| `file_id` | Google Drive file ID | Lets us **find and delete** all chunks of one file when it's updated |
| `category` | `returns_refunds`, `shipping` or `general_faq` (from the file name) | Filter search to one topic, reporting |
| `updated_at` | Time of ingestion | Know how fresh the knowledge is |

All of these are set in the **Default Data Loader → Options → Metadata** using expressions like `{{ $('Find files in ShopAnywhere folder').item.json.name }}`.

---

## 7. Similarity search: top results and similarity scores

When you search, Qdrant compares the question vector with stored vectors and returns the **top K** closest points, each with a **similarity score**.

- With Cosine distance the score is usually between **0 and 1**: **closer to 1 = more similar meaning.**
- The score is **relative**: compare results with each other, not against a magic number. As a rough feel with Gemini embeddings, a clearly relevant chunk scores noticeably higher than unrelated ones.
- **Top K** (Limit) = how many results to return. Too few: you may miss information. Too many: you add noise and cost. Start with **4**.

The **bottom part** of today's workflow is a search tester: open the chat, ask "How long do refunds take?", and see the 4 best chunks, each with its score and source. No LLM is involved – this is pure retrieval. Use it to check your knowledge base *before* you build the agent.

---

## 8. Keeping the knowledge base up to date (updating documents, avoiding duplicates)

**The problem:** if you run ingestion twice, every chunk is stored **twice**. Search then returns duplicates, and if a policy changed, the **old and new versions** both appear. The agent might quote the old rule.

**Our solution – "delete then insert" per file:**
1. Every chunk stores `metadata.file_id`.
2. Before inserting a file, delete all points where `metadata.file_id` = this file's ID.
3. Insert the fresh chunks.

So you can re-run ingestion as often as you like: each file always has exactly one up-to-date set of chunks.

**Why the payload index?** Qdrant Cloud may require an **index** on a field before you can filter by it (and indexes make filtering fast). The "Index metadata.file_id" step creates it once; if it already exists, the step just continues.

**Making it automatic (optional):** replace *Run ingestion* with:
- a **Schedule Trigger** (e.g. every night), or
- a **Google Drive Trigger** ("file updated" / "file created" in the folder) to re-ingest just the changed file.

**When a document is deleted** from Drive, also delete its points (same delete-by-filter call) – otherwise its knowledge stays in the agent.

---

## 9. Today's n8n nodes explained

### 9.1 Google Drive
- **What it does:** Works with files in Google Drive. Used **twice**:
  - **Search files and folders** (`Find files in ShopAnywhere folder`) – lists every file in your folder. *Filter → Folder* = paste the folder ID (the last part of the folder's URL). *Return All* is on.
  - **Download** (`Download file`) – downloads one file as binary data, using the ID from the search step.
- **Credential:** Google Drive OAuth2 (sign in with your Google account).
- **Tip:** use PDFs or text files. Google Docs need conversion (Download → Options → Google file conversion).

### 9.2 Default Data Loader
- Same node as Day 1 (Type of Data = **Binary**), but now with **four metadata fields** (source, file_id, category, updated_at). This is what makes sources and de-duplication possible.

### 9.3 Recursive Character Text Splitter
- Same as Day 1: Chunk Size 800, Overlap 100. Plugged into the Data Loader.

### 9.4 Embeddings Google Gemini
- Same model must be used here and in every node that later searches this collection (`gemini-embedding-001`, vector size 3072). **If you change the model, create a new collection** with the new vector size.

### 9.5 Qdrant Vector Store (built-in)
- **What it does:** The RAG connection to Qdrant. Modes:
  - **Insert Documents** – embeds and saves chunks (top of our workflow). If the collection doesn't exist, it can create it.
  - **Get Many** (`Qdrant Vector Store (search)`) – takes a **Prompt** (the question) and **Limit**, returns the top chunks with scores (bottom of our workflow).
  - **Retrieve Documents (as Tool for AI Agent)** – we'll use this on Day 3.
- **Key setting:** *Qdrant Collection* = `shopanywhere_kb`.
- **Credential:** Qdrant API (cluster URL + API key).

### 9.6 Qdrant (official community node)
- **What it does:** Full control of Qdrant: collections, points, payload, indexes, search, snapshots.
- **Use it for:** checking how many points a collection has, deleting points by filter (our de-duplication), creating payload indexes, or deleting a collection to start fresh.
- See section 4 for installing it and the HTTP-to-node swap table.

### 9.7 Helper nodes in the file
- **HTTP Request** – calls Qdrant's REST API directly (stand-in for the official node). Auth = a **Header Auth** credential with name `api-key` and your key as the value. *On Error* = "Continue", so "collection already exists" doesn't stop the run.
- **Code** (`Show results with scores`) – turns the search results into readable text for the chat.

---

## 10. Step-by-step lab

1. Upload the three sample PDFs to a new Google Drive folder, e.g. `ShopAnywhere KB`. Copy the folder ID from its URL.
2. Import `day2_knowledge_base_ingestion.json`.
3. Credentials: Google Drive OAuth2, Gemini API, Qdrant API, and a Header Auth (`api-key` = your Qdrant key).
4. In the 3 HTTP nodes replace `https://YOUR-CLUSTER-ID.REGION.cloud.qdrant.io:6333` with your cluster URL.
5. Paste your folder ID in **Find files in ShopAnywhere folder**.
6. Click **Execute workflow**. Then check the Qdrant dashboard: collection `shopanywhere_kb` should have points. Open one and look at its payload.
7. Run again. The number of points should stay **the same** (no duplicates).
8. Open the **Test search (chat)** and try:
   - "How long do refunds take?" → top result from `return_policy.pdf`.
   - "Is express delivery available in my village?" → `shipping_policy.pdf` (metro only).
   - "Do you sell cars?" → notice the **lower** scores: nothing really matches.

## 11. Try it yourself
- Edit `shipping_policy.pdf` (e.g. change Rs. 79 to Rs. 59), re-upload it to Drive, re-run ingestion and search again. Only the new value should appear.
- Install the official Qdrant node and replace the delete HTTP node with **Point → Delete**.
- Add a metadata field `language` = `en`.

## 12. Key words
| Word | Meaning |
|---|---|
| Ingestion | Loading documents into the knowledge base |
| Collection / Point / Payload | Qdrant's table / row / extra data |
| Vector size | Number of numbers in a vector; must match the embedding model |
| Cosine distance | How similarity is measured |
| Payload index | Makes filtering by a payload field allowed and fast |
| De-duplication | Making sure each chunk is stored only once |
