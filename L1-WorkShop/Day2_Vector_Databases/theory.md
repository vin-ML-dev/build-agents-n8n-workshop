# Day 2 – Vector Databases with Pinecone

**Hands-on project:** Chat with a PDF, now saved in Pinecone. Same as Day 1, but the PDF is saved in a real vector database, so it is not lost when n8n restarts.

**Learning outcome:** Understand what a vector database is, and connect your AI agent to Pinecone.

**Workflow files:** `day2_create_pinecone_index.json` (run once), `day2_chat_with_pdf_pinecone.json`, and `day2_delete_all_vectors.json` (only when you want to start fresh)

---

## 1. Why we need a vector database

On Day 1, the **Simple Vector Store** kept the PDF in n8n's memory. When n8n restarted, everything was lost, and you had to upload the PDF again.

A **vector database** is a real database for vectors. It:

- **saves vectors permanently**, even when n8n restarts
- **finds similar vectors very fast**, even among millions
- can be used by **many workflows** at the same time

Today you will swap the Simple Vector Store for **Pinecone**. Everything else in the workflow stays the same.

---

## 2. How is a vector database different from SQL or Google Sheets?

| | Google Sheets | SQL database (PostgreSQL) | Vector database (Pinecone) |
|---|---|---|---|
| **Stores** | Rows and columns | Tables of rows | Vectors, plus the text saved with them |
| **Example search** | "Show row 42" | "Orders where status = Shipped" | "Find the 4 chunks most similar in meaning to this question" |
| **How it matches** | Exact values | Exact values and ranges | **Similar meaning** |
| **Good for** | Small lists | Orders, customers, tickets, chat history | Knowledge for RAG |

**Simple rule:**
- Searching by **exact values**? Use SQL.
- Searching by **meaning**? Use a vector database.

The final project uses both: **Pinecone** for knowledge, and **PostgreSQL** for memory and tickets.

---

## 3. Pinecone basics

**Pinecone** is a vector database that runs in the cloud. It has a free plan called **Starter**.

### What is an index?

In Pinecone, an **index** is the place where your vectors are saved. It's the main container you create in your Pinecone account, and everything you save goes inside an index.

In our project, the index is called `shopanywhere-kb-legacy`. It holds all the chunks of the ShopAnywhere FAQ PDF.

- The **insert** node saves chunks **into** `shopanywhere-kb-legacy`.
- The **tool** node searches **in** `shopanywhere-kb-legacy`.

Both nodes use the **same index**. That's how the chat part finds what the upload part saved.

On the free Starter plan, you can have up to **5 indexes**. For example, you could keep `shopanywhere-kb-legacy` for this project and create another index for a different project.

> **Know SQL?** In a SQL database, an "index" means something different: a helper that makes lookups faster. In Pinecone, an index is the **container of your data**, so it's closer to a **table** in SQL.

### Pinecone words

| Pinecone word | What it means | Like in SQL | In our project |
|---|---|---|---|
| **Index** | A named place that holds your vectors | A table | `shopanywhere-kb-legacy` |
| **Record** | One saved item | A row | One chunk of the PDF |
| **Vector** | The numbers that show the chunk's meaning | – | 1,536 numbers from OpenAI |
| **Metadata** | Extra data saved with the record | Other columns | The chunk text and the file name (`source`) |

Every index has two settings that you choose once, when you create it:

- **Dimension:** how many numbers each vector has. It **must match** your embedding model.
- **Metric:** how Pinecone measures similarity. We use **cosine**, the usual choice for text.

---

## 4. Choosing your embedding model

The **dimension** of your index depends on your embedding model:

| Provider | Embedding model | Dimension |
|---|---|---|
| **OpenAI** (used in the workflow file) | `text-embedding-3-small` | **1536** |
| **Google Gemini** | `gemini-embedding-001` | **3072** |

Groq has no embedding models. If you use Groq for chat, use OpenAI or Gemini for embeddings.

> **Important rules:**
> 1. The index's **dimension must match** your embedding model.
> 2. Use the **same embedding model** for saving and for searching.
> 3. If you change the embedding model, **create a new index** with the new dimension and upload the PDF again.

---

## 5. Setting up your Pinecone account (free Starter plan)

1. Go to **app.pinecone.io** and sign up. Google login works.
2. Stay on the free **Starter** plan. You don't need to add a card.
3. In the menu on the left, open **API Keys**. Create a key and copy it. Save it somewhere safe.

You will create the index in the hands-on project (section 10, Step 1).

> ⚠️ **Keep your API key secret.** Don't share it in chats, screenshots or on GitHub.

### Two types of Pinecone index

Pinecone has two types of index. You need to know which one n8n can use:

| | Vector index | Document index |
|---|---|---|
| **What you save** | Records: an ID, a vector and metadata | Documents with named fields that you set up in advance (a "document schema") |
| **Who makes the vectors** | You, with your own embedding model | You, or Pinecone itself |
| **Works with n8n's Pinecone node** | **Yes** | Not for saving data yet |

Pinecone's docs call the vector index a "legacy" index. That only means it's the older design. It still works fully.

Our workflow makes the vectors with OpenAI and sends them to Pinecone, so we need a **vector index**. The Pinecone website may create a document index, so we create the index **from n8n** instead.

---

## 6. What changed from Day 1

The workflow is the same as Day 1. Only the vector store nodes are different:

| | Day 1 | Day 2 |
|---|---|---|
| **Vector store** | Simple Vector Store (in n8n's memory) | Pinecone Vector Store (in the cloud) |
| **What links the two parts** | Memory key `shopanywhere_faq` | Pinecone index `shopanywhere-kb-legacy` |
| **Replacing an old upload** | Clear Store = On | Clear Namespace = On, with namespace `shopanywhere` |
| **Files per upload** | One PDF | Several PDFs at once |
| **After n8n restarts** | Data is lost, so you upload again | **Data is still there** |

As on Day 1, **Part 1 (left)** prepares the document and **Part 2 (right)** answers questions.

```
PART 1:  Upload form → Data Loader → Text Splitter → Embeddings → Pinecone (save)
                                                                       │
                                                       same index: shopanywhere-kb-legacy
                                                                       │
PART 2:  Chat → AI Agent → uses tool → Pinecone (search) ← Embeddings
                  │
                  ├─ OpenAI Chat Model
                  └─ Simple Memory
```

---

## 7. Similarity search: top results and scores

### What is similarity search?

**Similarity search** means finding the saved vectors that are **closest** to a new vector.

In our project, it happens every time the agent searches:

1. The question is turned into a vector, using the **same embedding model** as the PDF chunks.
2. Pinecone compares the question's vector with **every saved chunk's vector**.
3. For each chunk, it works out a **similarity score**: a number that says how close the two vectors are.
4. It sorts the chunks by score, from highest to lowest.
5. It returns the **top K** chunks. We use K = 4.

Pinecone does the maths for you, very quickly, even with millions of chunks.

### An example

A customer asks: **"How long do I have to return my shoes?"**

Pinecone might return something like this:

| Rank | Chunk | Score |
|---|---|---|
| 1 | "Most items can be returned within 30 days of delivery..." | 0.82 |
| 2 | "Electronics can be returned within 10 days..." | 0.74 |
| 3 | "Refunds are processed within 5–7 working days..." | 0.61 |
| 4 | "We offer free shipping on orders above Rs. 999..." | 0.32 |

*These scores are only an example. Real scores depend on your model and documents.*

Chunks 1 and 2 are about returns, so they score highest. Chunk 4 is about shipping, so it scores much lower. The agent reads all 4 chunks and writes its answer mostly from the best ones.

### Understanding the score

- We use the **cosine** metric. With cosine, a **higher score means more similar**. For text, scores are usually between 0 and 1.
- **Compare scores with each other.** A relevant chunk scores clearly higher than unrelated ones. There is no single number that always means "good".
- When **nothing matches** (for example "Do you sell cars?"), all the scores are lower. Pinecone still returns 4 chunks, because it always returns the closest ones, even if they are not very close. That's why the system message tells the agent to say "I couldn't find that" when the chunks don't answer the question.

### Choosing Top K

**Top K** (called **Limit** in n8n) is how many chunks come back.

| Top K | What happens |
|---|---|
| Too small (e.g. 1) | The answer may be in the 2nd chunk, so the agent misses it |
| Too big (e.g. 20) | Lots of unrelated text, slower answers and higher cost |
| Good start | **3 to 5**. We use **4**. |

### Similarity search vs semantic search

You learned **semantic search** on Day 1. Are they the same thing? Almost:

| | Semantic search | Similarity search |
|---|---|---|
| **What it is** | The **goal**: search by **meaning**, not exact words | The **method**: find the vectors **closest** to a given vector |
| **Answers the question** | "What do we want?" | "How does the computer do it?" |
| **Works with** | Text (questions and documents) | Any vectors: text, images, audio, products and more |

**How they fit together:** to do **semantic search**, we turn text into vectors with an embedding model, then run a **similarity search** on those vectors.

So in our project, both words describe the same step: the agent's search in Pinecone. "Semantic" describes **what** we search for (meaning). "Similarity" describes **how** Pinecone finds it (closest vectors).

> Similarity search is not only for text. An online shop can turn product photos into vectors and use similarity search to show "products that look like this one". That's similarity search, but it isn't semantic search of text.

---

## 8. Avoiding duplicates

If you upload the same PDF twice, every chunk could be saved **twice**. Then search returns the same chunk twice, and if a policy changed, old and new versions both appear.

### What is a namespace?

A **namespace** is a **section inside an index**. One index can have several namespaces, and each one holds its own vectors. A search only looks in **one** namespace.

We save all ShopAnywhere documents in a namespace called `shopanywhere`.

### How we avoid duplicates

The **Pinecone Vector Store (insert)** node has two settings:
- **Namespace:** `shopanywhere`
- **Clear Namespace:** On

Before saving a new upload, it **deletes everything** in the `shopanywhere` namespace. Then it saves the new PDFs. So the namespace always holds exactly the latest upload, with no duplicates.

> ⚠️ **Clear Namespace only works when a namespace name is filled in.** If the namespace is empty, nothing is cleared, and every upload adds duplicates.

Because each upload replaces everything, **always upload all your PDFs together** (FAQ, return policy and shipping policy) in one go.

The search tool must use the **same namespace** (`shopanywhere`), or it searches an empty section and finds nothing.

### Starting fresh

To delete **all** vectors but keep the index, run `day2_delete_all_vectors.json` once. It clears both the `shopanywhere` namespace and the default namespace (where uploads went before we used a namespace).

---

## 9. n8n nodes you'll use

These nodes are the **same as Day 1**:

- **Upload PDFs (Form Trigger):** the upload page. It now accepts **several PDFs at once**.
- **Default Data Loader:** reads the PDF and gets its text
- **Recursive Character Text Splitter:** cuts the text into chunks (Chunk Size **800**, Overlap **100**)
- **Embeddings OpenAI:** turns text into vectors (`text-embedding-3-small`). Used twice: once to save and once to search.
- **When chat message received (Chat Trigger):** starts Part 2 when you send a chat message
- **FAQ Assistant (AI Agent):** reads the question, searches and writes the answer
- **OpenAI Chat Model:** the LLM that writes the answer
- **Simple Memory:** remembers the last 5 messages of the chat

These nodes are **new today**:

### One item per file (Code)
- The form sends all the PDFs together, as one item.
- This node splits them, so each PDF becomes its **own item**, with its file name in `fileName`.
- The Default Data Loader then saves each chunk with the right **source**, for example `return_policy.pdf`. Its `source` metadata is now `{{ $json.fileName }}`.

### Pinecone Vector Store (insert)
- Saves the chunks and their vectors in Pinecone.
- **Operation mode:** Insert Documents
- **Pinecone Index:** `shopanywhere-kb-legacy`
- **Namespace:** `shopanywhere` (in Options)
- **Clear Namespace:** On, so each upload replaces the old one
- **Credential:** Pinecone API (your API key)

### Pinecone Vector Store (FAQ tool)
- Searches Pinecone. The agent uses it as a tool.
- **Operation mode:** Retrieve Documents (As Tool for AI Agent)
- **Name:** `faq_documents`, the same name the system message uses
- **Pinecone Index:** `shopanywhere-kb-legacy`, the **same index** as the insert node
- **Namespace:** `shopanywhere`, the **same namespace** as the insert node (in Options)
- **Limit:** 4
- **Credential:** Pinecone API

---

## 10. Hands-on project: Chat with a PDF in Pinecone

You will use **two workflows, in this order**:

| Step | Workflow | When to run it |
|---|---|---|
| **Step 1** | `day2_create_pinecone_index.json` | **Once**, to create the index |
| **Step 2** | `day2_chat_with_pdf_pinecone.json` | To upload the PDF and chat |

> The chat workflow can only use an index that **already exists**. If you skip Step 1, you get the error "Index not found".

### Step 1: Create the index (run once)

1. At app.pinecone.io, open **Indexes**. If there is already an index called `shopanywhere-kb-legacy`, **delete it**.
2. In n8n, import `day2_create_pinecone_index.json`.
3. Create a **Header Auth** credential:
   - **Name:** `Api-Key`
   - **Value:** your Pinecone API key
4. Select this credential in the **Create Pinecone index** node.
5. **Using Gemini?** In the node's body, change `"dimension": 1536` to `"dimension": 3072`.
6. Click **Execute workflow**. A green result means the index was created.
7. At app.pinecone.io, open **Indexes**. You should see `shopanywhere-kb-legacy`. Wait until it shows as **Ready**.

The workflow creates the index with these settings:

| Setting | Value |
|---|---|
| **Name** | `shopanywhere-kb-legacy` |
| **Type** | Vector index |
| **Dimension** | `1536` (OpenAI `text-embedding-3-small`) |
| **Metric** | `cosine` |
| **Cloud and region** | AWS `us-east-1` (the only option on the free plan) |

You don't need this workflow again, unless you delete the index or change your embedding model.

### Step 2: Upload the PDF and chat

1. In n8n, import `day2_chat_with_pdf_pinecone.json`.
2. Create these credentials and select them in the matching nodes:
   - **OpenAI:** OpenAI Chat Model, Embeddings OpenAI (store) and Embeddings OpenAI (search)
   - **Pinecone API** (your API key): both Pinecone Vector Store nodes
3. Click **Execute workflow**. Open the **Upload PDFs** form and select **all the PDFs** from the `sample_docs` folder together (hold **Ctrl** to select several). Submit.
4. Click **Open chat** and ask these questions:

| Question | Expected answer |
|---|---|
| What products do you sell? | Electronics, home goods, fashion and books |
| Do you accept Cash on Delivery? | Yes, up to Rs. 10,000 |
| What are your support hours? | Mon–Sat, 9 AM–9 PM IST |
| Do you sell cars? | Says it couldn't find that in the FAQ and points to the support team |
| What is the capital of France? | Politely says it can only help with ShopAnywhere questions |

5. **Test that it's permanent:** restart n8n (or come back later) and ask a question again **without** uploading the PDF. It still works, because the data is saved in Pinecone.

### Check your data

**How many chunks were created?**
- **In n8n:** open the upload's execution and click **Pinecone Vector Store (insert)**. The number of output items is the number of chunks saved, one item per chunk.
- **In Pinecone:** open **Indexes → shopanywhere-kb-legacy**. The page shows the **record count**. Each record is one chunk. It can take a few seconds to update, so refresh if needed.

Upload the same PDFs again: the count should stay **the same**, because Clear Namespace replaces the old chunks.

**What is saved in each chunk?** In Pinecone, open the index, go to the **Browser** tab and click a record. You'll see:

| Field | What it is |
|---|---|
| `_id` | The record's unique ID |
| `text` | **The chunk text** from the PDF. This is what the agent reads. |
| `source` | The file name, for example `shopanywhere_faq.pdf` |
| `loc.lines.from` / `loc.lines.to` | Which lines of the PDF the chunk came from |
| `blobType`, `pdf.totalPages`, `pdf.info...` | Details about the PDF file, like its title and date. n8n adds these automatically. |

**Where is the vector?** Each record also holds its vector (1,536 numbers), but the Browser view usually hides it because it's so long. To see vectors, open the upload's execution in n8n and click **Embeddings OpenAI (store)**: its output shows the numbers made for each chunk.

**Which chunks did the agent find?** After a chat question, open the execution and click **Pinecone Vector Store (FAQ tool)**. It shows the 4 chunks that came back. This helps when an answer looks wrong.

### If something goes wrong

| Problem | Fix |
|---|---|
| "Index shopanywhere-kb-legacy not found" | Run Step 1 first. If you did, check the index name in Pinecone: it must be exactly `shopanywhere-kb-legacy`. |
| An error about the vector **dimension** | The index dimension doesn't match your embedding model. Delete the index and create it again with the right dimension (1536 for OpenAI, 3072 for Gemini). |
| "Inserting into a Pinecone index with a document schema is not supported yet" | The index was created on the Pinecone website. Delete it there, then create it with `day2_create_pinecone_index.json` (Step 1). |
| 401 or "unauthorized" error | Check your API key in the Pinecone API credential. In Step 1, the Header Auth name must be exactly `Api-Key`. |
| Step 1 shows "already exists" (409) | The index is already there. Skip Step 1, or delete the index first if you want to create it again. |
| The agent always says it couldn't find the answer | Make sure both Pinecone nodes use the **same index**, and that the PDF was uploaded. |
