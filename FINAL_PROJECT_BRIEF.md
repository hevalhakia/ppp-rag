# PPP-RAG FINAL PROJECT SPECIFICATION

**Proje Adı**: PPP-RAG (Pay Piyasası Prosedürleri RAG)  
**Tür**: Türkçe Yapay Zeka RAG Chatbot Sistemi  
**Tarih**: 18 Mart 2026  
**Status**: Production Ready (Optimization Phase)

---

## 1. PROJE ÖZETI

Türkiye Piyasalar Borsası (BvB) finansal prosedür belgelerini işlemek ile RAG (Retrieval-Augmented Generation) chatbot sistemi. 
Kullanıcı soruları → Semantic search → Groq LLM → Türkçe cevaplar.

---

## 2. VERİ PIPELINE'I

### 2.1 Giriş (Input)
- **Format**: 5 adet PDF dosyası (~440 sayfa)
- **İçerik**: Pay piyasası prosedürleri, işlem saatleri, pazarlar, emirler
- **Konum**: `data/raw_pdfs/`
- **Ana Belge**: pay-piyasasi-proseduru.pdf (375 sayfa)

### 2.2 İşleme Aşamaları

**AŞAMA 1: Sayfa Ayrıştırma** (`src/extract_pages.py`)
- Tool: PyMuPDF (fitz)
- Output: ~500 .txt dosyası
- Path: `data/pages/{pdf_adi}__sayfa_{no}.txt`

**AŞAMA 2: Metin Chunk'lama** (`src/chunk_olustur.py`)
- Tool: LangChain RecursiveCharacterTextSplitter
- Chunk boyutu: 500 karakter
- Overlap: 50 karakter
- Output: 2,457 .txt dosyası
- Path: `data/chunks/{sayfa_adi}__chunk_{no}.txt`

**AŞAMA 3: Embedding Oluşturma** (`src/embed.py`)
- Model: `emrecan/bert-base-turkish-cased-mean-nli-stsb-tr`
- Tool: Sentence-Transformers
- Boyut: 2,457 chunk × 768 dimension
- Output: 
  - `data/embeddings/embeddings.npy` (vektörler)
  - `data/embeddings/texts.pkl` (metinler)
  - `data/embeddings/filenames.pkl` (dosya adları)

**AŞAMA 4: Vector Index** (`src/search.py`)
- Index: FAISS (IndexFlatL2)
- Uzaklık: L2 Euclidean Distance
- Arama: `search(query, top_k)` fonksiyonu
- Persistence: `data/embeddings/faiss_index`

---

## 3. CHATBOT SISTEMI (`src/chatbot.py`)

### 3.1 Temel Parametreler
```
Model: llama-3.3-70b-versatile (Groq API)
Temperature: 0.1 (düşük = kesin cevaplar)
Max Tokens: 300
API: GROQ_API_KEY ortam değişkeninden
```

### 3.2 Dinamik top_k Seçimi
```
- "pazar", "pazarlar" soruları → top_k = 8
- "emir", "emri" soruları → top_k = 7
- Diğer sorgular → top_k = 6
```

### 3.3 Keyword Injection Sistemi

**İşlem Saatleri** ("saat", "seans", "açılış", "kapanış")
- Inject: `sayfa_153__chunk_2`, `sayfa_153__chunk_3`
- Sonuç: Açılış (09:40-10:00), Sürekli (10:00-18:00), Kapanış (18:00-18:07)

**Pazarlar** ("pazar", "pazarlar", "yip", "gsp", "ypah")
- Query: "YİP GSP YPAH Yakın İzleme Girişim Sermayesi"
- Top_k: 3 ek belge
- Sonuç: PiyasaTürleri detaylı açıklaması

**Emirler** ("emir", "emri", "limit", "kalanı iptal")
- Query: "limit emir piyasa emri kalanı iptal et"
- Top_k: 3 ek belge
- Sonuç: Emir tipleri ve işleyişi

### 3.4 System Message
```
"Pay Piyasası Prosedürleri hakkında sorulara Türkçe cevap ver. 
Belgede geçen bilgileri doğru ve eksiksiz ver ama cevabı kısa tut. 
Sadece soruyla ilgili bilgileri yaz, gereksiz detay ekleme."
```

### 3.5 Çalıştırma
```bash
export GROQ_API_KEY="your_key"
python src/main.py
```

---

## 4. ACCURACY TESTİ (`eval/evaluate.py`)

### 4.1 Baseline Sonuçlar
```
Total Queries: 10
Passing: 3
Failing: 7
Accuracy: 30.00%
```

### 4.2 Test Kategorileri
- Genel prosedürler (başarılı)
- İşlem akışları (başarısız)
- Spesifik veri talebileri (başarısız)
- Teknik tanımlar (başarılı)

---

## 5. TEKNOLOJİ STACK'İ

| Bileşen | Teknoloji | Sürüm |
|---------|-----------|-------|
| PDF İşleme | PyMuPDF | Latest |
| Text Split | LangChain | Latest |
| Embedding | Sentence-Transformers | emrecan/bert-base-turkish |
| Vector Search | FAISS | faiss-cpu |
| LLM | Groq | llama-3.3-70b-versatile |
| Python | 3.9.13 | |
| Env | venv | Isolated |

---

## 6. KLASÖRLERİ YAPISI

```
ppp-rag/
├── src/
│   ├── embed.py              # Embedding creation
│   ├── search.py             # FAISS retrieval
│   ├── chatbot.py            # Groq LLM integration
│   ├── main.py               # Terminal interface
│   ├── extract_pages.py      # [done] PDF → pages
│   ├── chunk_olustur.py      # [done] pages → chunks
│   └── pdf_oku.py            # [done] Testing
├── data/
│   ├── raw_pdfs/             # Original PDFs
│   ├── pages/                # ~500 pages (txt)
│   ├── chunks/               # 2,457 chunks (txt)
│   └── embeddings/           # [Generated]
│       ├── embeddings.npy
│       ├── texts.pkl
│       ├── filenames.pkl
│       └── faiss_index
├── eval/
│   ├── evaluate.py           # Accuracy test
│   └── results.txt           # Test results
├── requirements.txt
└── PROJECT_TECHNICAL_SPECIFICATION.md
```

---

## 7. KULLANICİ AKIŞI

```
Terminal başlar
  ↓
"Soru: " prompt'u gösterilir
  ↓
Kullanıcı soru yazıyor
  ↓
Keyword kontrol → top_k belirlenir
  ↓
FAISS search (top_k chunk)
  ↓
Keyword injection → ek belgeler eklenir
  ↓
Context oluşturulur (ek belgeler + FAISS sonuçları)
  ↓
Groq LLM'e gönderilir (system message + context + soru)
  ↓
Türkçe cevap döndürülür
  ↓
"Cevap: [metin]"
  ↓
"----------------------------------------"
[boş satır]
  ↓
"Soru: " prompt'u tekrar görünür
```

---

## 8. KÜTÜPHANELER

```
sentence-transformers      # Turkish BERT embeddings
numpy<2                    # Vector operations
faiss-cpu                  # Similarity search
groq                       # LLM API
openai                     # [Optional] Fallback
langchain                  # Text processing
pymupdf                    # PDF parsing
```

---

## 9. KURULUM VE ÇALIŞTURMA

```bash
# 1. Kütüphaneleri kur
pip install -r requirements.txt

# 2. Embedding'leri oluştur (ilk kez)
python src/embed.py

# 3. FAISS index'i oluştur
python src/search.py

# 4. Chatbot'u çalıştır
export GROQ_API_KEY="your_api_key"
python src/main.py

# 5. Accuracy test
python eval/evaluate.py
```

---

## 10. BAŞLICA ÖZELLİKLER

✓ **Semantic Search**: FAISS + Sentence-Transformers  
✓ **Groq LLM Integration**: Gerçek zamanlı cevaplar  
✓ **Keyword Injection**: Spesifik bilgiler (saatler, pazarlar, emirler)  
✓ **Dinamik top_k**: Soru türüne göre belge sayısı  
✓ **Türkçe Optimizasyon**: Turkish BERT modeli + Türkçe prompt  
✓ **Visitor Friendly**: Terminal UI, basit ve anlaşılır  

---

## 11. PERFORMANS

**İşlem Zamanı:**
- Embedding oluşturma: ~3-4 dakika (ilk kez)
- Sorguya yanıt: ~200-300ms
- Chatbot başlangıç: <1 saniye

**Kaynak Tüketimi:**
- Model (RAM): ~500MB
- Embedding file: ~7.5MB
- FAISS index: <10MB

---

## 12. ACCURACY İYİLEŞTİRME

**Kısa Dönem (Yapıldı):**
- Keyword injection eklendi
- Temperature 0.1'e düşürüldü
- top_k dinamik oldu
- System message optimize edildi

**Orta Dönem (Önerilir):**
- Chunk boyutu 500 → 1000 karakter
- Domain-specific fine-tune
- Hybrid search (FAISS + BM25)
- Query expansion

**Uzun Dönem:**
- Named Entity Recognition (NER)
- Knowledge Graph
- Few-shot learning

---

## 13. NOTLAR

- API key olmadan template mode çalışır (belgeler gösterilir)
- NumPy sürümü critical (numpy<2 gerekli)
- Turkish BERT model ilk kez indirilir (~400MB)
- Tüm cevaplar Türkçe zorunlu

---

## 14. YAPILACAKLAR CHECKLIST

- [x] PDF processing pipeline
- [x] Embedding generation (2,457 chunks)
- [x] FAISS indexing
- [x] Groq LLM integration
- [x] Keyword injection (3 kategori)
- [x] Terminal UI
- [x] Accuracy testing
- [ ] Production deployment
- [ ] Load testing
- [ ] Monitoring setup
- [ ] User feedback loop

---

**Son Güncelleme**: 18 Mart 2026  
**Proje Müdürü**: Computer Engineering Student  
**Version**: 1.0 (MVP Production Ready)
