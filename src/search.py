import os
import pickle
import numpy as np
import faiss
from sentence_transformers import SentenceTransformer

# Çalışma dizinini ayarla
os.chdir(os.path.dirname(os.path.abspath(__file__)))

# Embedding klasörü yolu
embeddings_folder = "../data/embeddings/"

# Embedding modelini yükle
print("📥 Embedding modeli yükleniyor...")
model = SentenceTransformer("emrecan/bert-base-turkish-cased-mean-nli-stsb-tr")
print("✓ Model yüklendi\n")

# Kaydedilmiş embedding'leri ve metinleri yükle
print("📂 Kaydedilmiş embedding'ler yükleniyor...")
embeddings_array = np.load(os.path.join(embeddings_folder, "embeddings.npy"))
with open(os.path.join(embeddings_folder, "texts.pkl"), 'rb') as f:
    texts_list = pickle.load(f)
with open(os.path.join(embeddings_folder, "filenames.pkl"), 'rb') as f:
    filenames_list = pickle.load(f)

print(f"✓ {len(texts_list)} chunk yüklendi\n")

# FAISS index oluştur (Eğer kaydedilen varsa yükle, yoksa yeni oluştur)
index_path = os.path.join(embeddings_folder, "faiss_index")
if os.path.exists(index_path):
    print("📥 FAISS index yükleniyor...")
    index = faiss.read_index(index_path)
    print("✓ Index yüklendi\n")
else:
    print("⚙️  FAISS index oluşturuluyor...")
    # Index oluştur (L2 distance)
    dimension = embeddings_array.shape[1]
    index = faiss.IndexFlatL2(dimension)
    index.add(embeddings_array.astype(np.float32))
    
    # Index'i kaydet
    faiss.write_index(index, index_path)
    print("✓ Index oluşturuldu ve kaydedildi\n")


def search(query, top_k=5):
    """
    Kullanıcı sorgusuna en benzer chunk'ları bul
    
    Args:
        query (str): Arama sorgusu (Türkçe)
        top_k (int): Döndürülecek en üst chunk sayısı (default: 5)
    
    Returns:
        list: En benzer chunk metinleri
    """
    
    # Sorguyu embedding'e dönüştür
    query_embedding = model.encode(query)
    query_embedding = np.array([query_embedding]).astype(np.float32)
    
    # FAISS'de benzer chunk'ları ara
    distances, indices = index.search(query_embedding, top_k)
    
    # Sonuçları topla
    results = []
    for idx in indices[0]:
        results.append({
            'text': texts_list[idx],
            'filename': filenames_list[idx]
        })
    
    return results


if __name__ == "__main__":
    # Test query
    test_query = "piyasa prosedürü nedir"
    print(f"🔍 Test sorgusu: '{test_query}'\n")
    
    results = search(test_query, top_k=3)
    
    print("📝 Sonuçlar:\n")
    for i, result in enumerate(results, 1):
        print(f"--- Hasil {i} ---")
        print(f"📄 Dosya: {result['filename']}")
        print(f"📖 Metin: {result['text'][:150]}...\n")
