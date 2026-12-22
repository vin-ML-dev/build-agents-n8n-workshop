# Day 1 – RAG Fundamentals
### Giving AI agents your company's knowledge

**Hands-on project:** Chat with a PDF – upload a company FAQ document and ask the AI questions about it.
**Workflow file:** `day1_chat_with_pdf.json`
**Sample document:** `../sample_docs/shopanywhere_faq.pdf`

**By the end of today you will:** understand how RAG works and build your first AI that answers from your own documents.

---

## 1. Quick recap of L0: AI Agent = LLM + Tools + System Prompt

In L0 you built agents using three pieces:

| Piece | What it is | Simple example |
|---|---|---|
| **LLM** (Large Language Model) | The "brain" that reads and writes text | Google Gemini |
| **Tools** | Things the agent can *do* besides talking | Search the web, read a sheet, send an email |
| **System Prompt** | The rules and personality you give the agent | "You are a polite support assistant. Only answer about ShopAnywhere." |

Plus **memory**, so the agent remembers earlier messages in the same chat.

Today we add one new, very important tool: **a search over your own documents.** That idea is called RAG.

---

## 2. Why LLMs struggle with company data

An LLM like Gemini has read a huge part of the public internet. But it has three big problems when you use it for *your* company:

1. **No private knowledge.** It has never seen ShopAnywhere's return policy. That document is inside the company, not on the internet.
2. **Knowledge cutoff.** The model learned from data up to a certain date. If the shipping charge changed last week, the model doesn't know.
3. **Hallucinations.** When an LLM doesn't know something, it often *makes up* an answer that sounds confident and correct but is wrong. For example: "Yes, you can return electronics within 60 days" when the real policy is 10 days.

For customer support, a wrong confident answer is worse than no answer. So we need a way to give the model the *right* information at the moment it answers.

---

## 3. What is RAG? The "open-book exam" for AI

**RAG = Retrieval-Augmented Generation.**

- **Retrieval** – find the relevant pieces of your documents.
- **Augmented** – add those pieces to the question you send to the LLM.
- **Generation** – the LLM writes the answer using those pieces.

**Analogy: open-book exam.**
- Without RAG, the LLM is a student writing an exam *from memory*. It may forget, or make things up.
- With RAG, the student is allowed to **open the textbook**, find the right page, and write the answer from it.

So the LLM doesn't need to "know" your policy. It only needs to **read** the right paragraph we give it, and explain it nicely.

```
Customer: "How many days do I have to return shoes?"
        │
        ▼
 1. Search the documents  →  finds: "Most items can be returned within 30 days of delivery."
        │
        ▼
 2. Send to LLM: question + that paragraph
        │
        ▼
 3. LLM answers: "You can return the shoes within 30 days of delivery."
```

---

## 4. What are embeddings? Turning text into numbers that capture meaning

Computers are good with numbers, not meaning. An **embedding** is a list of numbers (a *vector*) that represents the **meaning** of a piece of text.

- An **embedding model** (today: Google Gemini's embedding model) reads text and outputs a long list of numbers, for example 3,072 numbers.
- Texts with **similar meaning** get **similar numbers**, even if they use different words.

**Analogy: a map of meanings.** Imagine every sentence is a point on a giant map. Sentences about "returning items" sit in one neighbourhood; sentences about "delivery time" sit in another.

| Sentence | Where it lands on the "meaning map" |
|---|---|
| "How do I send back my order?" | Returns neighbourhood |
| "What is your return policy?" | Returns neighbourhood (very close to the one above) |
| "When will my parcel arrive?" | Delivery neighbourhood (far away) |

Finding relevant text = finding points on the map that are **close** to the question's point. The closeness is measured as a **similarity score** (you'll see real scores on Day 2).

> Important rule: you must use the **same embedding model** to embed the documents and to embed the question. Different models draw different maps.

---

## 5. Semantic search vs keyword search

| | Keyword search | Semantic search |
|---|---|---|
| How it works | Looks for the **same words** | Looks for the **same meaning** (using embeddings) |
| Question: "Can I send back my shoes?" | Misses a document that says "return items within 30 days" (no word "send back") | Finds it, because "send back" ≈ "return" |
| Good at | Exact codes, names, order IDs like SA-1001 | Natural questions written in the customer's own words |

Customers never use the exact words from your policy documents, so RAG uses **semantic search**.

---

## 6. Chunking: why and how documents are split

We don't embed a whole 20-page PDF as one piece. We cut it into smaller pieces called **chunks**.

**Why split?**
1. **Precision.** One embedding for a whole PDF is a blurry "average" of everything. A small chunk has one clear meaning, so search finds exactly the right paragraph.
2. **Limits and cost.** The LLM can only read a limited amount of text at once, and you pay for every token. Sending 4 small relevant chunks is cheaper and better than sending the whole document.

**How to split – two settings:**
- **Chunk size** – how big each piece is (in characters). Today: **800**.
- **Chunk overlap** – how many characters are repeated between neighbouring chunks. Today: **100**.

**Why overlap?** So a sentence that falls on the border of two chunks isn't cut in half and lost. Like photocopying a book page by page but repeating the last two lines of each page at the top of the next.

```
|---- chunk 1 (800 chars) ----|
                         |-- overlap 100 --|---- chunk 2 ----|
```

**Recursive splitting** means the splitter tries to cut at natural places first: paragraphs, then lines, then sentences, then words. So chunks stay readable.

| Chunk size | Effect |
|---|---|
| Too small (e.g. 100) | Chunks lose context ("within 10 days" – 10 days for what?) |
| Too big (e.g. 5,000) | Search becomes less precise, and costs go up |
| A good start | 500–1,000 characters with 10–20% overlap |

---

## 7. The complete RAG pipeline: Load → Split → Embed → Store → Search → Answer

RAG has **two phases**.

**Phase 1 – Indexing (done once, or whenever documents change)**
1. **Load** – read the document (PDF, Word, text) and pull out its text.
2. **Split** – cut the text into chunks.
3. **Embed** – turn every chunk into a vector.
4. **Store** – save the vectors + original text in a **vector store**.

**Phase 2 – Answering (every time a customer asks)**
5. **Search** – embed the question and find the most similar chunks.
6. **Answer** – give those chunks to the LLM, which writes the answer.

```
INDEXING:   PDF → Load → Split → Embed → Store (vector store)
                                                   ▲
ANSWERING:  Question → Embed → Search ─────────────┘ → top chunks → LLM → Answer
```

In today's workflow, the **top half** of the canvas is Phase 1 and the **bottom half** is Phase 2.

---

## 8. Today's n8n nodes explained

### 8.1 Chat Trigger (`When chat message received`)
- **What it does:** Starts the workflow every time someone sends a message in n8n's chat window.
- **What it outputs:** `chatInput` (the message text) and `sessionId` (a unique ID for that conversation).
- **Where to find the chat:** click **Open chat** at the bottom of the editor. Later you can make it a public web chat.
- **In our workflow:** starts Phase 2 (answering).

### 8.2 AI Agent (`FAQ Assistant (AI Agent)`)
- **What it does:** The "manager". It receives the question, decides which tool to use, calls it, and writes the final answer.
- **It has slots underneath** for: a **Chat Model** (required), **Memory** (optional) and **Tools** (optional).
- **Key setting – System Message:** our rules. We tell it to *always* search the FAQ first and to say "Sorry, that isn't covered in the FAQ" instead of guessing.
- **Why an agent, not just a chain?** The agent can decide *when* to search, and can search more than once for a complex question.

### 8.3 Google Gemini Chat Model
- **What it does:** Connects the agent to Google's Gemini LLM. This is the brain that reads chunks and writes answers.
- **Credential:** a Gemini API key from Google AI Studio (aistudio.google.com).
- **Key settings:** *Model* (we use a Flash model: fast and cheap; choose the latest Flash in the list) and *Temperature* (0.2 = calm, factual answers. Higher = more creative, which we don't want for support).

### 8.4 Default Data Loader
- **What it does:** **Step 1 – Load.** Takes the uploaded file (binary data) and extracts its text into "documents" that n8n's AI nodes understand.
- **Key settings:**
  - *Type of Data:* **Binary** (a file), not JSON.
  - *Mode:* Load all input data.
  - *Metadata:* extra labels saved with every chunk. We add `source` = the file name, so the agent can later say *where* the answer came from.
- **Connects to:** the vector store's **Document** slot.

### 8.5 Recursive Character Text Splitter
- **What it does:** **Step 2 – Split.** Cuts the loaded text into chunks.
- **Key settings:** *Chunk Size* = 800, *Chunk Overlap* = 100.
- **Connects to:** the Default Data Loader's **Text Splitter** slot.

### 8.6 Embeddings Google Gemini
- **What it does:** **Step 3 – Embed.** Turns text into vectors using Gemini's embedding model.
- **We use it twice:** once when **storing** chunks, once when **searching** (to embed the question). Both must use **the same model**.
- **Credential:** the same Gemini API key.

### 8.7 Simple Vector Store
- **What it does:** **Step 4 – Store** and **Step 5 – Search.** A vector database that lives inside n8n's memory.
- **Used in two modes in our workflow:**
  - **Insert Documents** (top) – saves chunks + vectors under the *memory key* `shopanywhere_faq`. *Clear Store* is on, so uploading again replaces the old PDF.
  - **Retrieve Documents (as Tool for AI Agent)** (bottom) – becomes a tool called `faq_documents` that the agent can call. *Limit (topK)* = 4 means "bring back the 4 most similar chunks".
- **The memory key is the link** between the two halves. Same key = same store.
- **Limitation:** everything is lost when n8n restarts, and it isn't meant for big data or production. Tomorrow we replace it with **Qdrant**, a real, permanent vector database.

### 8.8 Extra helper nodes in the file
- **Form Trigger (`Upload FAQ PDF`)** – gives you a simple web form with a file upload field to send the PDF in. (You could also use Google Drive – that's Day 2.)
- **Simple Memory** – the short-term memory from L0, so the agent remembers the last 5 messages of the chat.

---

## 9. How today's workflow fits together

```
TOP (Phase 1 – indexing)
Upload FAQ PDF (form) ──► Simple Vector Store (insert, key: shopanywhere_faq)
                              ├─ Embeddings Google Gemini (store)
                              └─ Default Data Loader ◄─ Recursive Character Text Splitter

BOTTOM (Phase 2 – answering)
When chat message received ──► FAQ Assistant (AI Agent)
                                  ├─ Google Gemini Chat Model
                                  ├─ Simple Memory
                                  └─ Simple Vector Store (tool, same key) ◄─ Embeddings Google Gemini (search)
```

## 10. Step-by-step lab

1. In n8n: **Workflows → Import from file** → choose `day1_chat_with_pdf.json`.
2. Create a **Google Gemini (PaLM) API** credential with your API key. Select it in the 3 Gemini nodes (chat model + 2 embeddings).
3. Click **Execute workflow**, open the **Upload FAQ PDF** form (Test URL) and upload `shopanywhere_faq.pdf`. Check that the insert node shows several items (one per chunk).
4. Click **Open chat** and ask:
   - "Do you accept Cash on Delivery?" → should mention up to Rs. 10,000.
   - "Can I change my address after ordering?" → only before shipping.
   - "What are your support hours?" → Mon–Sat, 9 AM–9 PM IST.
   - "Do you sell cars?" → should politely say it isn't in the FAQ.
5. Open the agent's execution log: see the tool call and the chunks it received. That is RAG happening.

> Upload and chat in the **same n8n session**: the Simple Vector Store is in memory, so a restart empties it.

## 11. Try it yourself
- Change *Chunk Size* to 100, re-upload, ask the same questions. What gets worse?
- Change *Limit* from 4 to 1. Does the agent miss information?
- Remove "always search the FAQ first" from the system message. Does it start answering from its own memory?

## 12. Key words
| Word | Meaning |
|---|---|
| RAG | Retrieval-Augmented Generation: search your documents, then let the LLM answer from them |
| Hallucination | A confident but made-up answer |
| Embedding / vector | A list of numbers that represents meaning |
| Chunk | A small piece of a document |
| Vector store | A database that stores vectors and finds similar ones |
| topK / Limit | How many most-similar chunks to return |
