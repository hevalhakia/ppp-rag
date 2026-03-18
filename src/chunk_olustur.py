import os
from langchain.text_splitter import RecursiveCharacterTextSplitter

# klasörler
input_folder = "../data/pages"      # 3. günde oluşturduğumuz txt dosyaları
output_folder = "../data/chunks"    # chunk'ları buraya kaydedeceğiz

os.makedirs(output_folder, exist_ok=True)

# chunk ayarları
splitter = RecursiveCharacterTextSplitter(
    chunk_size=500,
    chunk_overlap=50
)

# tüm txt dosyalarını oku
txt_dosyalari = [f for f in os.listdir(input_folder) if f.endswith(".txt")]

print(f"Toplam sayfa dosyası: {len(txt_dosyalari)}")

toplam_chunk = 0

for dosya_adi in txt_dosyalari:
    dosya_yolu = f"{input_folder}/{dosya_adi}"

    with open(dosya_yolu, "r", encoding="utf-8") as f:
        metin = f.read()

    # chunk'lara böl
    chunklar = splitter.split_text(metin)

    # her chunk'ı ayrı dosyaya kaydet
    for i, chunk in enumerate(chunklar):
        chunk_adi = dosya_adi.replace(".txt", f"__chunk_{i+1}.txt")
        chunk_yolu = f"{output_folder}/{chunk_adi}"

        with open(chunk_yolu, "w", encoding="utf-8") as f:
            f.write(chunk)

    toplam_chunk += len(chunklar)
    print(f"{dosya_adi} → {len(chunklar)} chunk")

print(f"\nTamamlandı! Toplam chunk: {toplam_chunk}")
