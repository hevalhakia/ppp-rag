import os
from search import search

# Groq API key al
api_key = os.getenv("GROQ_API_KEY")
has_api = bool(api_key)

if has_api:
    from groq import Groq
    client = Groq(api_key=api_key)


def get_answer(question):
    # Belgeler ara (pazar/emir soruları için daha fazla chunk)
    if any(w in question.lower() for w in ["pazar", "pazarlar"]):
        k = 8
    elif any(w in question.lower() for w in ["emir", "emri"]):
        k = 7
    else:
        k = 6
    
    results = search(question, top_k=k)
    retrieved_chunks = [r['text'] for r in results]
    extra_chunks = []
    
    # Pazar soruları için YİP, GSP, YPAH belgelerini ekle
    if any(w in question.lower() for w in ["pazar", "pazarlar", "yip", "gsp", "ypah", "girişim", "yakın izleme"]):
        pazar_query = search("YİP GSP YPAH Yakın İzleme Girişim Sermayesi", top_k=3)
        for r in pazar_query:
            if r['text'] not in retrieved_chunks and r['text'] not in extra_chunks:
                extra_chunks.append(r['text'])
    
    # Emir soruları için limit emir, piyasa emri belgelerini ekle
    if any(w in question.lower() for w in ["emir", "emri", "limit", "kalanı iptal", "piyasa emri"]):
        emir_query = search("limit emir piyasa emri kalanı iptal et", top_k=3)
        for r in emir_query:
            if r['text'] not in retrieved_chunks and r['text'] not in extra_chunks:
                extra_chunks.append(r['text'])
    
    # İşlem saati ve pazarlar ile ilgili sorular için sayfa_153 inject et
    keywords = ["saat", "seans", "açılış", "kapanış", "pazar", "pazarlar"]
    if any(kw.lower() in question.lower() for kw in keywords):
        chunks_dir = "../data/chunks"
        target_files = ["sayfa_153__chunk_2", "sayfa_153__chunk_3"]
        
        for target in target_files:
            try:
                for f in os.listdir(chunks_dir):
                    if target in f:
                        with open(os.path.join(chunks_dir, f), "r", encoding="utf-8") as file:
                            content = file.read()
                        if content not in retrieved_chunks and content not in extra_chunks:
                            extra_chunks.append(content)
                        break
            except:
                pass
    
    # Ek chunk'ları başa ekle
    all_chunks = extra_chunks + retrieved_chunks[:4]
    context = "\n\n".join(all_chunks)
    
    if has_api:
        # LLM'den cevap al
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {
                    "role": "system",
                    "content": "Pay Piyasası Prosedürleri hakkında sorulara Türkçe cevap ver. Belgede geçen bilgileri doğru ve eksiksiz ver ama cevabı kısa tut. Sadece soruyla ilgili bilgileri yaz, gereksiz detay ekleme."
                },
                {
                    "role": "user",
                    "content": f"Belgeler:\n{context}\n\nSoru: {question}\n\nCevap:"
                }
            ],
            temperature=0.1,
            max_tokens=300
        )
        answer = response.choices[0].message.content
        return answer
    else:
        # API yoksa belgeler göster
        text = f"Soru: {question}\n\nBulgular:\n"
        for i, r in enumerate(results, 1):
            text += f"\n--- {i} ---\n{r['text']}\n"
        return text


def main():
    print("RAG Chatbot")
    print("-" * 40)
    print("Sorunuzu yazin (exit = cikis)\n")
    
    while True:
        q = input("Soru: ").strip()
        
        if q.lower() == "exit":
            print("Cikis.")
            break
        
        if not q:
            print("Soru yazin.\n")
            continue
        
        print("Isleniyor...\n")
        ans = get_answer(q)
        print(f"Cevap: {ans}\n")
        print("-" * 40)
        print()


if __name__ == "__main__":
    main()


if __name__ == "__main__":
    run_chatbot()
