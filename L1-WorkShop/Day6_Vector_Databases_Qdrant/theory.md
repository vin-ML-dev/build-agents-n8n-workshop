# Day 2 – Vector Databases with Pinecone

**Hands-on project:** Chat with a PDF, now saved in Pinecone. Same as Day 1, but the PDF is saved in a real vector database, so it is not lost when n8n restarts.

**Learning outcome:** Understand what a vector database is, and connect your AI agent to Pinecone.

**Workflow file:** `day2_chat_with_pdf_pinecone.json`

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

| Pinecone word | What it means | Like in SQL | In our project |
|---|---|---|---|
| **Index** | A named place that holds your vectors | A table | `shopanywhere-kb` |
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

## 5. Setting up Pinecone (free Starter plan)

1. Go to **app.pinecone.io** and sign up. Google login works.
2. Stay on the free **Starter** plan. You don't need to add a card.
3. In the menu on the left, open **API Keys**. Create a key and copy it. Save it somewhere safe.
4. Open **Indexes** and click **Create index**:
   - **Name:** `shopanywhere-kb` (only lowercase letters, numbers and hyphens are allowed)
   - **Type:** a normal **dense vector** index. Don't choose an option with a document schema or a built-in embedding model.
   - **Dimension:** `1536` (or `3072` if you use Gemini)
   - **Metric:** `cosine`
   - **Cloud and region:** AWS `us-east-1` (the only option on the free plan)
5. Click **Create**. Wait until the index shows as **Ready**.

> ⚠️ **Keep your API key secret.** Don't share it in chats, screenshots or on GitHub.

---

## 6. What changed from Day 1

The workflow is the same as Day 1. Only the vector store nodes are different:

| | Day 1 | Day 2 |
|---|---|---|
| **Vector store** | Simple Vector Store (in n8n's memory) | Pinecone Vector Store (in the cloud) |
| **What links the two parts** | Memory key `shopanywhere_faq` | Pinecone index `shopanywhere-kb` |
| **Replacing an old upload** | Clear Store = On | Clear Namespace = On |
| **After n8n restarts** | Data is lost, so you upload again | **Data is still there** |

As on Day 1, **Part 1 (left)** prepares the document and **Part 2 (right)** answers questions.

```
PART 1:  Upload form → Data Loader → Text Splitter → Embeddings → Pinecone (save)
                                                                       │
                                                       same index: shopanywhere-kb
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

To stop this, the **Pinecone Vector Store (insert)** node has **Clear Namespace** turned on. Before saving a new upload, it deletes everything already in the index. So the index always holds just the latest PDF.

> A **namespace** is a section inside an index. We use the default one, so clearing it empties the index.

---

## 9. n8n nodes you'll use

These nodes are the **same as Day 1**:

- **Upload FAQ PDF (Form Trigger):** the upload page for the PDF
- **Default Data Loader:** reads the PDF and gets its text
- **Recursive Character Text Splitter:** cuts the text into chunks (Chunk Size **800**, Overlap **100**)
- **Embeddings OpenAI:** turns text into vectors (`text-embedding-3-small`). Used twice: once to save and once to search.
- **When chat message received (Chat Trigger):** starts Part 2 when you send a chat message
- **FAQ Assistant (AI Agent):** reads the question, searches and writes the answer
- **OpenAI Chat Model:** the LLM that writes the answer
- **Simple Memory:** remembers the last 5 messages of the chat

These nodes are **new today**:

### Pinecone Vector Store (insert)
- Saves the chunks and their vectors in Pinecone.
- **Operation mode:** Insert Documents
- **Pinecone Index:** `shopanywhere-kb`
- **Clear Namespace:** On, so each upload replaces the old one
- **Credential:** Pinecone API (your API key)

### Pinecone Vector Store (FAQ tool)
- Searches Pinecone. The agent uses it as a tool.
- **Operation mode:** Retrieve Documents (As Tool for AI Agent)
- **Name:** `faq_documents`, the same name the system message uses
- **Pinecone Index:** `shopanywhere-kb`, the **same index** as the insert node
- **Limit:** 4
- **Credential:** Pinecone API

---

## 10. Hands-on project: Chat with a PDF in Pinecone

1. Set up Pinecone and create the `shopanywhere-kb` index (section 5).
2. In n8n, import `day2_chat_with_pdf_pinecone.json`.
3. Create these credentials and select them in the matching nodes:
   - **OpenAI:** OpenAI Chat Model, Embeddings OpenAI (store) and Embeddings OpenAI (search)
   - **Pinecone API** (your API key): both Pinecone Vector Store nodes
4. Click **Execute workflow**. Open the **Upload FAQ PDF** form and upload `shopanywhere_faq.pdf` from the `sample_docs` folder.
5. Open your index at **app.pinecone.io**. It should now have records. Click one and look at its text and metadata.
6. Click **Open chat** and ask these questions:

| Question | Expected answer |
|---|---|
| What products do you sell? | Electronics, home goods, fashion and books |
| Do you accept Cash on Delivery? | Yes, up to Rs. 10,000 |
| What are your support hours? | Mon–Sat, 9 AM–9 PM IST |
| Do you sell cars? | Says it couldn't find that in the FAQ and points to the support team |
| What is the capital of France? | Politely says it can only help with ShopAnywhere questions |

7. **Test that it's permanent:** restart n8n (or come back later) and ask a question again **without** uploading the PDF. It still works, because the data is saved in Pinecone.

### If something goes wrong

| Problem | Fix |
|---|---|
| "Index shopanywhere-kb not found" | Check the index name in Pinecone. It must be exactly `shopanywhere-kb`. |
| An error about the vector **dimension** | The index dimension doesn't match your embedding model. Create a new index with the right dimension (1536 for OpenAI, 3072 for Gemini). |
| An error about a **document schema** | The index was created with the wrong type. Delete it and create a normal dense vector index. |
| 401 or "unauthorized" error | Check your API key in the Pinecone API credential. |
| The agent always says it couldn't find the answer | Make sure both Pinecone nodes use the **same index**, and that the PDF was uploaded. |
