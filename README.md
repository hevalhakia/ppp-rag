# PPP-RAG - Pay Piyasası Prosedürleri RAG Chatbot

Turkish financial procedures chatbot using Retrieval-Augmented Generation (RAG) with semantic search and Groq LLM.

## 📋 Features

- **Semantic Search**: FAISS vector similarity search
- **Turkish BERT**: Domain-specific Turkish language embeddings
- **Groq LLM**: Real-time answer generation (llama-3.3-70b)
- **Keyword Injection**: Smart document retrieval for trading times, market types, and order types
- **Terminal UI**: Simple command-line interface
- **Accuracy Testing**: Built-in evaluation framework

## 🚀 Quick Start

### 1. Prerequisites
```bash
python 3.9+
pip
```

### 2. Installation
```bash
# Clone and enter directory
cd ppp-rag

# Create and activate venv
python -m venv .venv
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 3. Setup (First Time Only)
```bash
# Generate embeddings from PDF chunks
python src/embed.py

# Build FAISS index
python src/search.py
```

### 4. Run Chatbot
```bash
export GROQ_API_KEY="your_groq_api_key"
python src/main.py
```

## 📊 System Architecture

```
PDF Documents (5 files, ~440 pages)
    ↓
Extract Pages (~500 txt files)
    ↓
Chunk Text (2,457 chunks, 500 chars each)
    ↓
Generate Embeddings (2,457 × 768 vectors)
    ↓
Build FAISS Index
    ↓
User Query → Semantic Search + Keyword Injection → Groq LLM → Turkish Answer
```

## 🎯 Usage Examples

```
Soru: İşlem saati nedir?
Cevap: Açılış: 09:40 - 10:00
       Sürekli İşlem: 10:00 - 18:00
       Kapanış: 18:00 - 18:07

Soru: Pazarlar nelerdir?
Cevap: YİP (Yıldız Pazar), GSP (Girişim Sermayesi), YPAH...

Soru: Emir tipleri?
Cevap: Limit emir, piyasa emri, kalanı iptal et...
```

## 📁 Project Structure

```
ppp-rag/
├── src/
│   ├── embed.py           # Create embeddings
│   ├── search.py          # FAISS vector search
│   ├── chatbot.py         # Groq LLM integration
│   ├── main.py            # Terminal interface
│   ├── extract_pages.py   # PDF → pages
│   ├── chunk_olustur.py   # pages → chunks
│   └── pdf_oku.py         # Testing utility
├── data/
│   ├── raw_pdfs/          # Original PDFs
│   ├── pages/             # Extracted pages
│   ├── chunks/            # Text chunks
│   └── embeddings/        # [Generated] Vectors
├── eval/
│   └── evaluate.py        # Accuracy tests
├── requirements.txt
├── .gitignore
└── README.md
```

## 🔧 Configuration

**chatbot.py settings:**
- Model: `llama-3.3-70b-versatile`
- Temperature: 0.1 (deterministic)
- Max tokens: 300
- Embedding model: `emrecan/bert-base-turkish-cased-mean-nli-stsb-tr`

**Dynamic retrieval:**
- Market questions → top_k=8
- Order questions → top_k=7
- Others → top_k=6

**Keyword injection:**
- "saat, seans, açılış, kapanış" → İşlem saati belgelerini ekle
- "pazar, pazarlar" → Market type belgelerini ekle
- "emir, emri, limit" → Order type belgelerini ekle

## 📈 Performance

- Embedding generation: ~3-4 min (first time)
- Query response: ~200-300ms
- Memory: ~500MB model + 32MB embeddings

## ✅ Testing

```bash
# Run accuracy evaluation
python eval/evaluate.py

# Current baseline: 30% accuracy
# Test set: 10 domain-specific questions
```

## 🔑 API Key

Get Groq API key from https://console.groq.com/

```bash
export GROQ_API_KEY="your_key_here"
```

Or add to `.env` file (git-ignored).

## 📚 Tech Stack

| Component | Technology |
|-----------|-----------|
| PDF Processing | PyMuPDF |
| Text Splitting | LangChain |
| Embeddings | Sentence-Transformers |
| Vector Search | FAISS |
| LLM | Groq |
| Language | Python 3.9+ |

## 🎓 Dependencies

```
sentence-transformers>=2.0
numpy<2
faiss-cpu
groq
langchain
pymupdf
```

## 📝 Notes

- GROQ_API_KEY required for LLM mode (templates shown without it)
- First embedding generation downloads ~400MB model
- Turkish BERT optimized for financial terminology
- All responses in Turkish (enforced in system message)

## 🚧 Future Improvements

- [ ] Chunk size optimization (500 → 1000 chars)
- [ ] Domain-specific BERT fine-tuning
- [ ] Hybrid search (semantic + BM25)
- [ ] Knowledge graph integration
- [ ] Entity recognition (NER)

## 👤 Author

Computer Engineering Student - University Project  
Created: March 18, 2026

## 📄 License

Educational Use Only
