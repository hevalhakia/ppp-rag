import os
import pickle
import numpy as np
from sentence_transformers import SentenceTransformer

# Çalışma dizinini ayarla
os.chdir(os.path.dirname(os.path.abspath(__file__)))

# Klasör yollarını tanımla
chunks_folder = "../data/chunks/"
embeddings_folder = "../data/embeddings/"

# Embeddings klasörünü oluştur (yoksa)
os.makedirs(embeddings_folder, exist_ok=True)

# Embedding modelini yükle
print("📥 Embedding modeli yükleniyor...")
model = SentenceTransformer("emrecan/bert-base-turkish-cased-mean-nli-stsb-tr")
print("✓ Model yüklendi\n")

# Chunk dosyalarının listesini al
chunk_files = sorted([f for f in os.listdir(chunks_folder) if f.endswith(".txt")])
print(f"📂 Toplam {len(chunk_files)} chunk dosyası bulundu\n")

# Verileri depolamak için listeler
embeddings_list = []
texts_list = []
filenames_list = []

# Her chunk dosyasını işle
print("⚙️  Embedding'ler oluşturuluyor...")
for i, filename in enumerate(chunk_files):
    filepath = os.path.join(chunks_folder, filename)
    
    # Chunk dosyasını oku
    with open(filepath, 'r', encoding='utf-8') as f:
        text = f.read()
    
    # Embedding oluştur
    embedding = model.encode(text)
    
    # Litelere ekle
    embeddings_list.append(embedding)
    texts_list.append(text)
    filenames_list.append(filename)
    
    # İlerleme göster (her 100'de bir)
    if (i + 1) % 100 == 0:
        print(f"  {i + 1}/{len(chunk_files)} işlendi...")

print(f"✓ Tüm {len(chunk_files)} chunk işlendi\n")

# Embedding'leri numpy array'e dönüştür
embeddings_array = np.array(embeddings_list)
print(f"📊 Embedding'lerin boyutu: {embeddings_array.shape}")
print(f"   (chunk sayısı: {embeddings_array.shape[0]}, embedding boyutu: {embeddings_array.shape[1]})\n")

# Embedding'leri kaydet (.npy formatında)
embeddings_path = os.path.join(embeddings_folder, "embeddings.npy")
np.save(embeddings_path, embeddings_array)
print(f"💾 Embedding'ler kaydedildi: {embeddings_path}")

# Chunk metinlerini kaydet (.pkl formatında)
texts_path = os.path.join(embeddings_folder, "texts.pkl")
with open(texts_path, 'wb') as f:
    pickle.dump(texts_list, f)
print(f"💾 Chunk metinleri kaydedildi: {texts_path}")

# Dosya adlarını kaydet (.pkl formatında)
filenames_path = os.path.join(embeddings_folder, "filenames.pkl")
with open(filenames_path, 'wb') as f:
    pickle.dump(filenames_list, f)
print(f"💾 Dosya adları kaydedildi: {filenames_path}")

print("\n✅ Embedding işlemi tamamlandı!")
