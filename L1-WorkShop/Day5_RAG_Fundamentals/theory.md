# Day 1 – RAG Fundamentals

**Hands-on project:** Chat with a PDF. Upload a company FAQ document and ask the AI questions about it.

**Learning outcome:** Understand how RAG works and build your first AI that answers from your own documents.

---

## 1. Quick recap of L0: AI Agent = LLM + Tools + System Prompt

An AI agent is made of three parts:

| Part | What it is | Example |
|---|---|---|
| **LLM** | The AI model that reads and writes text | Google Gemini |
| **Tools** | Actions the agent can take | Search the web, read a sheet, send an email |
| **System Prompt** | The rules you give the agent | "You are a polite support assistant. Only answer about ShopAnywhere." |

Today you will give the agent a new tool: **searching your own documents**.

---

## 2. Why LLMs struggle with company data

An LLM learned from public internet data. It has three problems when you use it for a company:

1. **No private knowledge.** It has never seen the company's own documents, like ShopAnywhere's return policy.
2. **Knowledge cutoff.** It only knows information up to a certain date. It doesn't know about recent changes.
3. **Hallucinations.** When it doesn't know the answer, it may make one up. The answer sounds correct but is wrong.

For customer support, a wrong answer is a big problem. So we need to give the AI the correct information when it answers.

---

## 3. What is RAG?

**RAG** stands for **Retrieval-Augmented Generation**.

- **Retrieval:** find the parts of your documents that match the question.
- **Augmented:** add those parts to the question.
- **Generation:** the LLM writes the answer using those parts.

The LLM doesn't need to already know your company's rules. It reads the right text and answers from it.

```
Customer: "How many days do I have to return shoes?"
        │
        ▼
1. Search the documents → finds: "Most items can be returned within 30 days of delivery."
        │
        ▼
2. Send the question + that text to the LLM
        │
        ▼
3. LLM answers: "You can return the shoes within 30 days of delivery."
```

---

## 4. What are embeddings?

An **embedding** is a list of numbers that represents the **meaning** of a piece of text. This list of numbers is also called a **vector**.

- An **embedding model** turns text into these numbers. Today you will use Google Gemini's embedding model.
- Texts with a **similar meaning** get **similar numbers**, even if they use different words.

| Sentence | Meaning |
|---|---|
| "How do I send back my order?" | About returns |
| "What is your return policy?" | About returns (very similar to the one above) |
| "When will my parcel arrive?" | About delivery (very different) |

To find the right text, the computer compares the numbers. Numbers that are close mean the texts are similar.

> **Rule:** Always use the **same embedding model** for your documents and for the question. Different models give different numbers.

---

## 5. Semantic search vs keyword search

| | Keyword search | Semantic search |
|---|---|---|
| **How it works** | Looks for the **same words** | Looks for the **same meaning** |
| **Question:** "Can I send back my shoes?" | Misses text that says "return items within 30 days", because the words are different | Finds it, because "send back" means "return" |
| **Good for** | Exact words, names, order IDs like SA-1001 | Questions written in the customer's own words |

Customers rarely use the exact words from your documents. That's why RAG uses **semantic search**.

---

## 6. Chunking: why and how documents are split

Before you embed a document, you cut it into small pieces called **chunks**.

**Why split?**

1. **Better results.** A small chunk is about one topic, so the search can find exactly the right part.
2. **Lower cost.** The LLM can only read a limited amount of text at once, and you pay for the text you send. Sending a few small chunks is cheaper than sending the whole document.

**How to split.** There are two settings:

- **Chunk size:** how many characters are in each chunk. Today: **800**.
- **Chunk overlap:** how many characters are repeated between two chunks that are next to each other. Today: **100**.

Overlap makes sure a sentence on the edge of two chunks is not cut in half and lost.

```
|---- chunk 1 (800 characters) ----|
                        |-- overlap 100 --|---- chunk 2 ----|
```

| Chunk size | What happens |
|---|---|
| Too small (e.g. 100) | Chunks lose important details |
| Too big (e.g. 5,000) | Search is less accurate and costs more |
| Good starting point | 500–1,000 characters, with 10–20% overlap |

---

## 7. The complete RAG pipeline

**Load → Split → Embed → Store → Search → Answer**

RAG works in **two parts**.

**Part 1: Prepare the documents** (done once, or when the documents change)

1. **Load:** read the document and get its text.
2. **Split:** cut the text into chunks.
3. **Embed:** turn each chunk into a vector.
4. **Store:** save the vectors and the text in a **vector store** (a database for vectors).

**Part 2: Answer questions** (done every time a customer asks)

5. **Search:** turn the question into a vector and find the most similar chunks.
6. **Answer:** send those chunks to the LLM, which writes the answer.

```
PREPARE:   PDF → Load → Split → Embed → Store
                                          ▲
ANSWER:    Question → Embed → Search ─────┘ → best chunks → LLM → Answer
```

In today's workflow, the **top half** is Part 1 and the **bottom half** is Part 2.

---

## 8. n8n nodes you'll use

### Chat Trigger
- Starts the workflow when someone sends a message in the n8n chat.
- Click **Open chat** at the bottom of the screen to use it.

### AI Agent
- Receives the question, uses the search tool, and writes the answer.
- It has slots underneath to connect a **Chat Model**, **Memory** and **Tools**.
- **System Message:** the rules for the agent. Our rules tell it to always search the FAQ first, and to say "Sorry, that isn't covered in the FAQ" if it can't find the answer.

### Google Gemini Chat Model
- Connects the agent to the Gemini LLM, which reads the chunks and writes the answer.
- **Credential:** a Gemini API key from Google AI Studio (aistudio.google.com).
- **Model:** choose the latest **Flash** model. It is fast and low-cost.
- **Temperature:** set to **0.2** for clear, factual answers. A higher number makes answers more creative, which we don't want for support.

### Recursive Character Text Splitter
- Cuts the document text into chunks.
- **Settings:** Chunk Size = **800**, Chunk Overlap = **100**.
- It tries to cut at natural places first (paragraphs, then lines, then sentences), so chunks stay easy to read.

### Embeddings Google Gemini
- Turns text into vectors.
- It is used **twice**: once to embed the chunks, and once to embed the question. Both must use the **same model**.
- **Credential:** the same Gemini API key.

---

## 9. Hands-on project: Chat with a PDF

1. In n8n, go to **Workflows → Import from file** and choose `day1_chat_with_pdf.json`.
2. Create a **Google Gemini (PaLM) API** credential with your API key. Select it in all three Gemini nodes (the chat model and the two embeddings nodes).
3. Click **Execute workflow**. Open the **Upload FAQ PDF** form and upload `shopanywhere_faq.pdf` from the `sample_docs` folder.
4. Click **Open chat** and ask these questions:

| Question | Expected answer |
|---|---|
| Do you accept Cash on Delivery? | Yes, up to Rs. 10,000 |
| Can I change my address after ordering? | Only before the order is shipped |
| What are your support hours? | Mon–Sat, 9 AM–9 PM IST |
| Do you sell cars? | Politely says it isn't in the FAQ |

5. Open the agent's execution log. You can see the search and the chunks it found. This is RAG in action.

> **Tip:** Upload the PDF and chat without restarting n8n. If n8n restarts, the uploaded document is cleared and you need to upload it again.
