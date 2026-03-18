import os
import sys

# src klasörünü path'e ekle
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../src'))

from search import search

# Çalışma dizinini ayarla
os.chdir(os.path.dirname(os.path.abspath(__file__)))

# Test verilen - Soru ve beklenen cevaplar
test_set = [
    {
        "question": "Pay piyasası prosedürü nedir",
        "expected_keywords": ["piyasa", "prosedür", "işlem"]
    },
    {
        "question": "Borsada hisse senedi nasıl işlem görür",
        "expected_keywords": ["hisse", "işlem", "alış", "satış"]
    },
    {
        "question": "Teorik fiyat hesaplanması nasıl yapılır",
        "expected_keywords": ["fiyat", "hesap", "teorik"]
    },
    {
        "question": "Algoritmik işlemler nedir",
        "expected_keywords": ["algoritma", "işlem", "sistem"]
    },
    {
        "question": "Piyasa düzenlemeleri ve kuralları",
        "expected_keywords": ["kural", "düzenleme", "piyasa", "prosedür"]
    },
    {
        "question": "Emanetçi hizmetleri nasıl çalışır",
        "expected_keywords": ["emanet", "hizmet", "pay", "saklama"]
    },
    {
        "question": "Ticari işlemler nasıl gerçekleşir",
        "expected_keywords": ["ticari", "işlem", "taraf", "sözleşme"]
    },
    {
        "question": "Borsa tarafından desteklenen veri formatları",
        "expected_keywords": ["veri", "format", "sistem", "borsa"]
    },
    {
        "question": "Oyun İyi Yönetim prensipleri",
        "expected_keywords": ["yönetim", "prensip", "kural"]
    },
    {
        "question": "Raporlama ve denetim prosedürleri",
        "expected_keywords": ["rapor", "denetim", "prosedür", "kayıt"]
    }
]


def check_relevance(retrieved_text, expected_keywords):
    """
    Alınan metin'in beklenen anahtar kelimeleri içerip içermediğini kontrol et
    
    Args:
        retrieved_text (str): Alınan chunk metin
        expected_keywords (list): Beklenen anahtar kelimeler
    
    Returns:
        bool: En az %50 anahtar kelime içeriyorsa True
    """
    
    text_lower = retrieved_text.lower()
    matched_keywords = sum(1 for keyword in expected_keywords if keyword.lower() in text_lower)
    
    # %50'den fazlasını içeriyorsa başarılı kabul et
    threshold = len(expected_keywords) * 0.5
    return matched_keywords >= threshold


def evaluate():
    """
    RAG sistemi'ni test et ve doğruluğunu ölç
    """
    
    print("=" * 60)
    print("📊 PAY PİYASASI RAG CHATBOT - DOĞRULUK DEĞERLENDİRMESİ")
    print("=" * 60)
    print(f"\n📝 {len(test_set)} test sorusu değerlendirilecek\n")
    
    results = []
    
    for i, test in enumerate(test_set, 1):
        question = test["question"]
        expected_keywords = test["expected_keywords"]
        
        print(f"📌 Test {i}/{len(test_set)}: {question}")
        
        # Arama yap
        search_results = search(question, top_k=3)
        
        # En üst sonuç al
        if search_results:
            retrieved_text = search_results[0]['text']
            filename = search_results[0]['filename']
            
            # Doğruluk kontrolü yap
            is_relevant = check_relevance(retrieved_text, expected_keywords)
            
            results.append(is_relevant)
            
            status = "✓ BAŞARILI" if is_relevant else "✗ BAŞARISIZ"
            print(f"   Sonuç: {status}")
            print(f"   📄 Dosya: {filename}")
            print(f"   📖 Metin: {retrieved_text[:80]}...\n")
        else:
            print(f"   ✗ BAŞARISIZ - Sonuç bulunamadı\n")
            results.append(False)
    
    # Sonuçları hesapla
    correct = sum(results)
    total = len(results)
    accuracy = (correct / total) * 100 if total > 0 else 0
    
    # Özet yazdır
    print("=" * 60)
    print("📊 SONUÇLAR:")
    print("=" * 60)
    print(f"✓ Doğru Sonuç: {correct}/{total}")
    print(f"✗ Yanlış Sonuç: {total - correct}/{total}")
    print(f"📈 Doğruluk Oranı: {accuracy:.2f}%\n")
    
    # Sonuçları dosyaya kaydet
    output_file = "results.txt"
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write("PAY PİYASASI RAG CHATBOT - DOĞRULUK DEĞERLENDİRMESİ\n")
        f.write("=" * 60 + "\n\n")
        
        for i, test in enumerate(test_set, 1):
            f.write(f"Test {i}: {test['question']}\n")
            f.write(f"Sonuç: {'✓ BAŞARILI' if results[i-1] else '✗ BAŞARISIZ'}\n\n")
        
        f.write("=" * 60 + "\n")
        f.write(f"Doğru Sonuç: {correct}/{total}\n")
        f.write(f"Yanlış Sonuç: {total - correct}/{total}\n")
        f.write(f"Doğruluk Oranı: {accuracy:.2f}%\n")
    
    print(f"💾 Sonuçlar kaydedildi: {output_file}\n")
    
    return accuracy


if __name__ == "__main__":
    evaluate()
