# Day 2 – Vector Databases with Qdrant

**Hands-on project:** ShopAnywhere Knowledge Base. Load the company's FAQ and policies into Qdrant with an automatic ingestion workflow.

**Learning outcome:** Build a permanent, searchable knowledge base that your AI agent can use.

---

## 1. What is a vector database?

On Day 1, the Simple Vector Store lost everything when n8n restarted. A **vector database** is a real database. It **saves vectors permanently** and finds similar ones very fast, even among millions.

### How is it different from SQL or Google Sheets?

| | Google Sheets | SQL database (PostgreSQL) | Vector database (Qdrant) |
|---|---|---|---|
| **Stores** | Rows and columns | Tables of rows | Vectors, plus the text and labels saved with them |
| **Example search** | "Show row 42" | "Orders where status = Shipped" | "Find the 4 chunks most similar in meaning to this question" |
| **How it matches** | Exact values | Exact values and ranges | **Similar meaning** |
| **Good for** | Small lists | Orders, customers, tickets, chat history | Knowledge for RAG |

**Simple rule:**
- Searching by **exact values**? Use SQL.
- Searching by **meaning**? Use a vector database.

The final project uses both: **Qdrant** for knowledge, and **PostgreSQL** for memory and tickets.

---

## 2. Qdrant basics: collections, points, vectors and payload

**Qdrant** (say "quadrant") is a vector database. It has a free cloud plan.

| Qdrant word | What it means | Like in SQL | In our project |
|---|---|---|---|
| **Collection** | A named place that holds one kind of data | A table | `shopanywhere_kb` |
| **Point** | One saved item | A row | One chunk of a document |
| **Vector** | The numbers that show the chunk's meaning | – | 1,536 numbers from OpenAI |
| **Payload** | Extra data saved with the point | Other columns | The chunk text and its metadata |

Every collection has two settings that you choose once, when you create it:

- **Vector size:** how many numbers each vector has. It **must match** your embedding model.
- **Distance:** how Qdrant measures similarity. We use **Cosine**, the usual choice for text.

This is what one point looks like in Qdrant:

```json
{
  "id": "a1b2-...",
  "vector": [0.012, -0.044, ... 1536 numbers],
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

## 3. Choosing your embedding model

Today you only need an **embedding model**. There is no chat model yet.

| Provider | Embedding model | Vector size |
|---|---|---|
| **OpenAI** (used in the workflow file) | `text-embedding-3-small` | **1536** |
| **Google Gemini** | `gemini-embedding-001` | **3072** |

Groq has no embedding models. If you use Groq for chat later, use OpenAI or Gemini here.

> **Important rules:**
> 1. The collection's **vector size must match** your embedding model.
> 2. Use the **same embedding model** for saving and for searching, today and on every later day.
> 3. If you change the embedding model, **delete the collection** and run the ingestion again.

---

## 4. Setting up Qdrant Cloud (free plan)

1. Go to **cloud.qdrant.io** and sign up.
2. Click **Create cluster** and choose the **Free** plan and a region close to you.
3. When it's ready, copy the **Cluster URL**. It looks like `https://xxxx.region.cloud.qdrant.io:6333`.
4. Create an **API key** for the cluster and copy it. You can only see it once, so save it somewhere safe.
5. Open the cluster's **Dashboard**. Later, you will see your collection and points here.

> ⚠️ **Keep your API key secret.** Don't share it in chats, screenshots or on GitHub.

> **Tip:** Free clusters can pause when they aren't used for a while. If n8n can't connect, open the Qdrant website and resume the cluster.

---

## 5. Qdrant nodes in n8n

There are **two different Qdrant nodes**. Don't mix them up:

| Node | Where it comes from | What it's for |
|---|---|---|
| **Qdrant Vector Store** | Built into n8n | RAG work: saving documents and searching them |
| **Qdrant** (by Qdrant) | Installed separately | Managing the database: creating collections, deleting points, counting points and more |

### Installing the Qdrant node (optional)

- **n8n Cloud:** click **+** to open the nodes panel, search for **Qdrant**, choose the one made by Qdrant and click **Install**. Your n8n admin may need to allow it.
- **Self-hosted n8n:** go to **Settings → Community nodes → Install** and enter `@qdrant/n8n-nodes-qdrant`.

### Why the workflow uses HTTP Request nodes

The workflow does three management steps with **HTTP Request** nodes instead. That way it works even if the Qdrant node isn't installed. These nodes do exactly the same job. If you install the Qdrant node, you can swap them:

| HTTP node in the workflow | Same step in the Qdrant node |
|---|---|
| Create collection (if missing) | Collection → Create |
| Index metadata.file_id | Payload index → Create |
| Delete old chunks of this file | Point → Delete (with a filter) |

---

## 6. The ingestion workflow: Google Drive → Split → Embed → Qdrant

**Ingestion** means putting documents into the knowledge base. It is Part 1 of RAG from Day 1, but now it is automatic and permanent.

```
Run ingestion
  → Create collection (if missing)
  → Index metadata.file_id
  → Find files in ShopAnywhere folder   (Google Drive: one item per file)
  → Delete old chunks of this file      (Qdrant: remove the old version)
  → Download file                       (Google Drive: get the PDF)
  → Qdrant Vector Store (insert)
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

When you search, Qdrant compares the question's vector with the saved vectors. It returns the **top K** closest points, each with a **similarity score**.

- The score is usually between **0 and 1**. **Closer to 1 means more similar.**
- Compare scores with each other. A relevant chunk scores clearly higher than unrelated ones. There is no single "good" number.
- **Top K** (called **Limit** in n8n) is how many results come back. Too few can miss information. Too many add unrelated text and cost more. Start with **4**.

**Part 2** of today's workflow is a search tester. Open the chat, ask a question and see the 4 best chunks with their scores and sources. No chat model is used here, only search. Use it to check your knowledge base **before** you build the agent on Day 3.

---

## 9. Keeping the knowledge base up to date

**The problem:** if you run the ingestion twice, every chunk is saved **twice**. Then search returns the same chunk twice. And if a policy changed, the old and the new versions both appear, so the agent might give the old rule.

**Our solution: delete, then insert, for each file.**

1. Every chunk saves its `metadata.file_id`.
2. Before saving a file, delete all points with that file's `file_id`.
3. Save the new chunks.

Now you can run the ingestion as often as you like. Each file always has exactly one up-to-date set of chunks.

**Why the "Index metadata.file_id" step?** Qdrant Cloud may need an **index** on a field before you can filter by it. An index also makes filtering faster. This step creates the index once. If it already exists, the workflow just continues.

**Running it automatically (optional):** replace **Run ingestion** with a **Schedule Trigger** (for example, every night) or a **Google Drive Trigger** (when a file is created or updated).

**When you delete a document from Drive,** also delete its points from Qdrant. Otherwise the agent still knows its old content.

---

## 10. n8n nodes you'll use

### Manual Trigger (`Run ingestion`)
- Starts Part 1 when you click **Execute workflow**.

### HTTP Request
- Sends a request directly to Qdrant. Used for three steps: create the collection, create the index and delete old chunks.
- **Credential:** **Header Auth**, with name `api-key` and your Qdrant API key as the value.
- **On Error** is set to **Continue**, so a message like "collection already exists" doesn't stop the workflow.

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

### Qdrant Vector Store
- Connects RAG to Qdrant. Used in two modes today:
  - **Insert Documents** (Part 1): saves the chunks and their vectors.
  - **Get Many** (Part 2): takes the question and returns the top chunks with their scores. **Limit** = 4.
- On Day 3 you will use a third mode, **Retrieve Documents (As Tool for AI Agent)**.
- **Qdrant Collection:** `shopanywhere_kb`
- **Credential:** Qdrant API (your Cluster URL and API key).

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
   - **Qdrant API** (Cluster URL and API key): both Qdrant Vector Store nodes
   - **Header Auth** (name `api-key`, value = your Qdrant API key): all three HTTP Request nodes
4. In the three HTTP Request nodes, replace `https://YOUR-CLUSTER-ID.REGION.cloud.qdrant.io:6333` with your Cluster URL.
5. In **Find files in ShopAnywhere folder**, paste your folder ID.
6. **Using Gemini instead of OpenAI?** Swap both embeddings nodes for **Embeddings Google Gemini** (`gemini-embedding-001`). Then, in **Create collection (if missing)**, change `"size": 1536` to `"size": 3072`.
7. Click **Execute workflow**. Open the Qdrant dashboard: the collection `shopanywhere_kb` should now have points. Open one and look at its payload.
8. Run the workflow again. The number of points should stay **the same**, because there are no duplicates.
9. Click **Open chat** and try these searches:

| Search | What you should see |
|---|---|
| How long do refunds take? | Top result from `return_policy.pdf` |
| Is express delivery available in my village? | A result from `shipping_policy.pdf` (express delivery is for metro cities only) |
| Do you sell cars? | **Lower** scores, because nothing really matches |

> **Getting a "vector dimension" or "wrong vector size" error?** The collection was created with a different vector size from your embedding model. For example, it was made with Gemini (3072) and you now use OpenAI (1536). Delete the `shopanywhere_kb` collection in the Qdrant dashboard and run the workflow again.
