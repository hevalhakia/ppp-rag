# BIST Procedures RAG Chatbot

A Turkish question-answering chatbot over Borsa İstanbul's public equity market procedures
(*Pay Piyasası Prosedürleri*). It finds the relevant passages in the documents and asks an LLM to
answer in Turkish from those passages.

I built this prototype during my ERP internship at Borsa İstanbul (January to February 2026) as an
assignment from the AI team, presented it to them, and put this version on GitHub in March 2026. It is
a personal prototype, not an official Borsa İstanbul product. Use the official documents for real
decisions.

**Stack:** Python · Sentence-Transformers (Turkish BERT) · FAISS · LangChain text splitter · PyMuPDF · Groq (Llama 3.3 70B)

## How it works

```
5 PDFs (about 440 pages)
  → page text (PyMuPDF)
  → 2,457 chunks (500 characters, 50 overlap)
  → Turkish sentence embeddings (768 dimensions)
  → FAISS index

question → nearest chunks + keyword-triggered chunks → Llama 3.3 70B → answer in Turkish
```

Semantic search alone missed common questions about trading hours, markets and order types. For those
topics the bot also adds specific passages when it sees certain keywords.

## Run it

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

python src/embed.py               # once, a few minutes
export GROQ_API_KEY="your_key"    # free key: https://console.groq.com
python src/main.py
```

Without a key, the bot shows the passages it found instead of a written answer.

## How good is it?

`eval/evaluate.py` asks 10 questions and checks whether the top search result contains the expected
keywords. It passes **3 of 10**. The test covers the search step only, not the final answers or the
keyword-triggered passages.

Broad questions are the main weakness. The next steps I would take:

- combine keyword search (BM25) with vector search
- rerank the results with a cross-encoder
- build a larger test set that also scores the written answers

## Project structure

| Path | Content |
|---|---|
| `src/extract_pages.py`, `src/chunk_olustur.py` | PDF → pages → chunks |
| `src/embed.py`, `src/search.py` | Embeddings and FAISS search |
| `src/chatbot.py`, `src/main.py` | Prompt, LLM call, terminal interface |
| `eval/evaluate.py` | Search test |
| `data/` | Source PDFs, pages and chunks |
| `FINAL_PROJECT_BRIEF.md` | Technical notes (Turkish) |
